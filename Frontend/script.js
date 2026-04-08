async function readPDF(file) {
    const reader = new FileReader();

    return new Promise((resolve) => {
        reader.onload = async function() {
            const pdf = await pdfjsLib.getDocument(new Uint8Array(this.result)).promise;
            let text = "";

            for (let i = 1; i <= pdf.numPages; i++) {
                let page = await pdf.getPage(i);
                let content = await page.getTextContent();

                let strings = content.items.map(item => item.str);
                text += strings.join(" ") + " ";
            }

            resolve(text);
        };

        reader.readAsArrayBuffer(file);
    });
}

async function scanResume() {
    let text = document.getElementById("resumeText").value;
    let fileInput = document.getElementById("pdfUpload");

    if (fileInput.files.length > 0) {
        text = await readPDF(fileInput.files[0]);
    }

    let res = await fetch("http://127.0.0.1:5000/scan", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ text: text })
    });

    let data = await res.json();

    let result = "";

    if (data.emails) {
        result += "⚠️ Emails: " + data.emails.join(", ") + "<br>";
    }

    if (data.phones) {
        result += "⚠️ Phones: " + data.phones.join(", ") + "<br>";
    }

    result += "<br>📊 Privacy Score: " + data.score + "%";

    document.getElementById("result").innerHTML = result;
}

function logout() {
    localStorage.removeItem("user");
    window.location = "login.html";
}