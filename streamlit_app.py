import asyncio
from pathlib import Path
import time

import streamlit as st
import inngest
from dotenv import load_dotenv
import os
import requests

load_dotenv()

st.set_page_config(page_title="RAG Ingest PDF", page_icon="📄", layout="centered")


@st.cache_resource
def get_inngest_client() -> inngest.Inngest:
    return inngest.Inngest(app_id="rag_app", is_production=False)


def save_uploaded_pdf(file) -> Path:
    uploads_dir = Path("uploads")
    uploads_dir.mkdir(parents=True, exist_ok=True)
    file_path = uploads_dir / file.name
    file_bytes = file.getbuffer()
    file_path.write_bytes(file_bytes)
    return file_path


async def send_rag_ingest_event(pdf_path: Path) -> None:
    client = get_inngest_client()
    await client.send(
        inngest.Event(
            name="rag/ingest_pdf",
            data={
                "pdf_path": str(pdf_path.resolve()),
                "source_id": pdf_path.name,
            },
        )
    )


st.title("Upload a PDF to Ingest")

# Add a button to clear session state
if st.button("Clear Upload History"):
    if 'processed_files' in st.session_state:
        del st.session_state.processed_files
    if 'last_uploaded' in st.session_state:
        del st.session_state.last_uploaded
    st.rerun()

uploaded = st.file_uploader("Choose a PDF", type=["pdf"], accept_multiple_files=False)

if uploaded is not None:
    # Use a more robust check to prevent automatic re-execution
    file_key = f"{uploaded.name}_{uploaded.size}_{uploaded.getvalue()[:100].hex()}"
    
    if 'processed_files' not in st.session_state:
        st.session_state.processed_files = set()
    
    if file_key not in st.session_state.processed_files:
        # Show upload button to confirm processing
        if st.button(f"Process {uploaded.name}", key=f"process_{uploaded.name}"):
            with st.spinner("Uploading and triggering ingestion..."):
                try:
                    path = save_uploaded_pdf(uploaded)
                    # Kick off the event and block until the send completes
                    asyncio.run(send_rag_ingest_event(path))
                    # Small pause for user feedback continuity
                    time.sleep(0.3)
                    st.session_state.processed_files.add(file_key)
                    st.success(f"Successfully processed: {path.name}")
                except Exception as e:
                    st.error(f"Error processing file: {str(e)}")
        else:
            st.info(f"Ready to process: {uploaded.name}. Click the button above to start.")
    else:
        st.success(f"✅ {uploaded.name} already processed successfully!")

st.divider()
st.title("Ask a question about your PDFs")


async def send_rag_query_event(question: str, top_k: int) -> None:
    client = get_inngest_client()
    result = await client.send(
        inngest.Event(
            name="rag/query_pdf_ai",
            data={
                "question": question,
                "top_k": top_k,
            },
        )
    )

    return result[0]


def _inngest_api_base() -> str:
    # Local dev server default; configurable via env
    return os.getenv("INNGEST_API_BASE", "http://127.0.0.1:8288/v1")


def fetch_runs(event_id: str) -> list[dict]:
    url = f"{_inngest_api_base()}/events/{event_id}/runs"
    resp = requests.get(url)
    resp.raise_for_status()
    data = resp.json()
    return data.get("data", [])


def wait_for_run_output(event_id: str, timeout_s: float = 300.0, poll_interval_s: float = 1.0) -> dict:
    start = time.time()
    last_status = None
    while True:
        runs = fetch_runs(event_id)
        if runs:
            run = runs[0]
            status = run.get("status")
            last_status = status or last_status
            if status in ("Completed", "Succeeded", "Success", "Finished"):
                return run.get("output") or {}
            if status in ("Failed", "Cancelled"):
                raise RuntimeError(f"Function run {status}")
        if time.time() - start > timeout_s:
            raise TimeoutError(f"Timed out waiting for run output (last status: {last_status})")
        time.sleep(poll_interval_s)


with st.form("rag_query_form"):
    question = st.text_input("Your question")
    top_k = st.number_input("How many chunks to retrieve", min_value=1, max_value=20, value=5, step=1)
    submitted = st.form_submit_button("Ask")

    if submitted and question.strip():
        with st.spinner("Sending event and generating answer..."):
            try:
                # Fire-and-forget event to Inngest for observability/workflow
                event_id = asyncio.run(send_rag_query_event(question.strip(), int(top_k)))
                st.info(f"Query sent! Event ID: {event_id}")
                
                # Poll the local Inngest API for the run's output
                with st.spinner("Processing your question (this may take a few minutes)..."):
                    output = wait_for_run_output(event_id)
                    answer = output.get("answer", "")
                    sources = output.get("sources", [])
                    num_contexts = output.get("num_contexts", 0)

                st.subheader("Answer")
                st.write(answer or "(No answer generated)")
                if sources:
                    st.caption(f"Sources ({len(sources)} found, {num_contexts} contexts used)")
                    for s in sources:
                        st.write(f"- {s}")
                        
            except TimeoutError as e:
                st.error(f"Query timed out: {str(e)}")
                st.info("The query is still processing in the background. Try refreshing the page or asking a simpler question.")
            except Exception as e:
                st.error(f"Error processing query: {str(e)}")
                st.info("Please try again or check if the FastAPI server is running properly.")

