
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
