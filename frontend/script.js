
const API_URL = "http://127.0.0.1:8000";

// Get HTML elements
const pdfFile = document.getElementById("pdf-file");
const uploadBtn = document.getElementById("upload-btn");
const uploadStatus = document.getElementById("upload-status");

const questionInput = document.getElementById("question");
const askBtn = document.getElementById("ask-btn");

const answerContainer = document.getElementById("answer");
const sourcesContainer = document.getElementById("sources");

// Store the ID of the uploaded document
let currentDocumentId = null;


// =====================================
// 1. UPLOAD PDF
// =====================================

uploadBtn.addEventListener("click", async () => {

    const file = pdfFile.files[0];

    // Check whether a file was selected
    if (!file) {
        uploadStatus.textContent = "Please select a PDF file first.";
        return;
    }

    // Check file extension
    if (!file.name.toLowerCase().endsWith(".pdf")) {
        uploadStatus.textContent = "Only PDF files are allowed.";
        return;
    }

    // Prepare the file for uploading
    const formData = new FormData();
    formData.append("file", file);

    uploadBtn.disabled = true;
    uploadBtn.textContent = "Uploading...";
    uploadStatus.textContent = "Processing your PDF...";

    try {

        const response = await fetch(`${API_URL}/upload`, {
            method: "POST",
            body: formData
        });

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.detail || "Upload failed.");
        }

        // Save the document ID returned by FastAPI
        currentDocumentId = data.document_id;
        // Automatically load the uploaded PDF
        const pdfURL = `${API_URL}/documents/${currentDocumentId}/file`;

        
        await loadPDF(pdfURL);

        uploadStatus.textContent =
            `Successfully uploaded ${data.filename}. ` +
            `${data.pages_extracted} pages and ` +
            `${data.chunks_created} chunks processed.`;

        // Enable question answering after successful upload
        askBtn.disabled = false;

        answerContainer.textContent =
            "Your PDF is ready! Ask a question about it.";

    } catch (error) {

        uploadStatus.textContent = error.message;
        currentDocumentId = null;

    } finally {

        uploadBtn.disabled = false;
        uploadBtn.textContent = "Upload Document";

    }

});


// =====================================
// 2. ASK AI A QUESTION
// =====================================

askBtn.addEventListener("click", async () => {

    const question = questionInput.value.trim();

    // Check whether a document has been uploaded
    if (!currentDocumentId) {
        answerContainer.textContent =
            "Please upload a PDF before asking questions.";
        return;
    }

    // Check whether the question is empty
    if (!question) {
        answerContainer.textContent =
            "Please enter a question.";
        return;
    }

    askBtn.disabled = true;
    askBtn.textContent = "Thinking...";

    answerContainer.textContent = "Generating your answer...";
    sourcesContainer.innerHTML = "";

    try {

        const response = await fetch(`${API_URL}/ask`, {

            method: "POST",

            headers: {
                "Content-Type": "application/json"
            },

            body: JSON.stringify({
                question: question,
                document_id: currentDocumentId
            })

        });

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.detail || "Failed to generate answer.");
        }

        // Display AI-generated answer
        answerContainer.textContent = data.answer;

        // Display source documents and page numbers
        if (data.sources && data.sources.length > 0) {

            data.sources.forEach(source => {

                const sourceElement = document.createElement("div");

                sourceElement.textContent =
                    `${source.filename} - Page ${source.page_number}`;

                sourcesContainer.appendChild(sourceElement);

            });

        } else {

            sourcesContainer.textContent = "No sources available.";

        }

    } catch (error) {

        answerContainer.textContent =
            `Error: ${error.message}`;

    } finally {

        askBtn.disabled = false;
        askBtn.textContent = "Ask AI";

    }

});


// =====================================
// 3. INITIAL PAGE SETTINGS
// =====================================

// Disable asking questions until a PDF is uploaded
askBtn.disabled = true;




// ======================================
// PDF VIEWER
// ======================================

// Configure PDF.js worker
pdfjsLib.GlobalWorkerOptions.workerSrc =
    "https://cdnjs.cloudflare.com/ajax/libs/pdf.js/3.11.174/pdf.worker.min.js";

// PDF viewer variables
let pdfDocument = null;
let currentPage = 1;
let currentScale = 1.0;
let isRendering = false;
let pendingPage = null;

// Canvas setup
const pdfCanvas = document.getElementById("pdf-canvas");
const pdfContext = pdfCanvas.getContext("2d");

// Toolbar elements
const pageNum = document.getElementById("page-num");
const pageCount = document.getElementById("page-count");

const prevPageBtn = document.getElementById("prev-page");
const nextPageBtn = document.getElementById("next-page");

const zoomInBtn = document.getElementById("zoom-in");
const zoomOutBtn = document.getElementById("zoom-out");

const zoomLevel = document.getElementById("zoom-level");
const pdfPlaceholder = document.getElementById("pdf-placeholder");


// ======================================
// LOAD PDF
// ======================================

async function loadPDF(pdfURL) {

    try {
        pdfPlaceholder.textContent = "Loading PDF...";

        const loadingTask = pdfjsLib.getDocument(pdfURL);

        pdfDocument = await loadingTask.promise;

        currentPage = 1;
        currentScale = 1.0;

        pageCount.textContent = pdfDocument.numPages;

        pdfPlaceholder.style.display = "none";
        pdfCanvas.style.display = "block";

        updateToolbar();

        await renderPage(currentPage);

    } catch (error) {

        console.error("PDF loading error:", error);

        pdfCanvas.style.display = "none";
        pdfPlaceholder.style.display = "block";
        pdfPlaceholder.textContent = "Unable to load PDF.";

    }
}


// ======================================
// RENDER PDF PAGE
// ======================================

async function renderPage(pageNumber) {

    if (!pdfDocument) return;

    if (isRendering) {
        pendingPage = pageNumber;
        return;
    }

    isRendering = true;

    try {

        const page = await pdfDocument.getPage(pageNumber);

        const viewport = page.getViewport({
            scale: currentScale
        });

        pdfCanvas.width = viewport.width;
        pdfCanvas.height = viewport.height;

        const renderTask = page.render({
            canvasContext: pdfContext,
            viewport: viewport
        });

        await renderTask.promise;

        pageNum.textContent = pageNumber;

        updateToolbar();

    } catch (error) {

        console.error("Page rendering error:", error);

    } finally {

        isRendering = false;

        if (pendingPage !== null) {

            const nextPageToRender = pendingPage;

            pendingPage = null;

            renderPage(nextPageToRender);
        }
    }
}


// ======================================
// UPDATE TOOLBAR
// ======================================

function updateToolbar() {

    if (!pdfDocument) return;

    pageNum.textContent = currentPage;

    prevPageBtn.disabled = currentPage <= 1;

    nextPageBtn.disabled =
        currentPage >= pdfDocument.numPages;

    zoomLevel.textContent =
        Math.round(currentScale * 100) + "%";
}


// ======================================
// PAGE NAVIGATION
// ======================================

prevPageBtn.addEventListener("click", () => {

    if (currentPage <= 1) return;

    currentPage--;

    renderPage(currentPage);

});


nextPageBtn.addEventListener("click", () => {

    if (!pdfDocument) return;

    if (currentPage >= pdfDocument.numPages) return;

    currentPage++;

    renderPage(currentPage);

});


// ======================================
// ZOOM CONTROLS
// ======================================

zoomInBtn.addEventListener("click", () => {

    if (!pdfDocument) return;

    currentScale = Math.min(currentScale + 0.2, 3.0);

    renderPage(currentPage);

});


zoomOutBtn.addEventListener("click", () => {

    if (!pdfDocument) return;

    currentScale = Math.max(currentScale - 0.2, 0.4);

    renderPage(currentPage);

});
