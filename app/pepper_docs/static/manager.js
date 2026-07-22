/**
 * In this file all requests regarding the document management are defined:
 * - loadFiles() = returns a list with all files stored in the Haystack DocumentStore
 * - uploadFile(event) = uploads a file to the server
 * - deleteFile(file) = deletes a file on the server
 */

const fileList = document.querySelector('#fileList')

async function loadFiles() {

    function getElement(file) {
        return `
            <div class="fileListItem">
                <span>${file}</span>
                <button class="danger" onclick="deleteFile('${file}')">
                    Delete
                
                </button>
            </div>
        `
    }

    await request('/documents/list/', 'GET', undefined, {}, false,
        data => {
            fileList.innerHTML = data.map(file => getElement(file)).join('')
        })
}

async function uploadFile(event) {
    if (accessToken == null) {
        alert("Please Login")
        return
    }

    event.preventDefault();

    const form = event.target
    const formData = new FormData(form);
    const name = formData.get("name")

    await request(`/documents/add/?name=${name}`, 'POST', formData, {}, true,
        async data => {
            form.reset()
            await loadFiles()
            const outputSentence = (!data.startsWith("Error")) ? "Successfully " : ""
            alert(outputSentence + data + ".")
        })
}

async function deleteFile(file) {

    const filename = file.split('(')[0].trim()

    if (!confirm("Are you sure you want to delete the file '" + filename + "'?")) {
        return
    }

    await request(`/documents/remove/?names_seperated_by_comma=${filename}`, 'POST', undefined, {}, true,
        async data => {
            alert("Successfully " + data + ".")
            await loadFiles()
        })
}
