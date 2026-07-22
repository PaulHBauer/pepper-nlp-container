/**
 * The file outlines the query server request, establishes a message object, and stores the messages in an array.
 */

const messageWrapper = document.querySelector('#messageContainer')

const messages = []

function addUserMessage(text) {
    messages.push({text, from: 'user'})
}

function addAiMessage(text, details) {
    messages.push({text, details, from: 'ai'})
}

async function sendQuery(event) {
    event.preventDefault();

    const form = event.target
    const formData = new FormData(form);
    const query = formData.get('query')
    form.reset()

    addUserMessage(query)
    renderMessages()

    await request(`/query/complex/${query}`, 'GET', undefined, {}, true,
        data => {
            let responseDetails = "No additional information available.";

            if(data.response_type === "answer") {
                responseDetails = data.answer_extracted + " (from '" + data.document_name + "' page " + data.document_page + ")"
            }

            addAiMessage(data.response_sentence, responseDetails)

            renderMessages()
        })
}

function renderMessages() {
    messageWrapper.innerHTML = messages.map(message => Message(message)).join('')

    window.scroll({
        top: 100000000,
        left: 0,
        behavior: "smooth",
    });
}

function Message(message) {
    return `
        <div class="messageWrapper ${message.from}MessageWrapper">
            <div class="message">
                <div class="messageText">${message.text}</div>
                ${message.details ? `<div class="messageDetails">${message.details}</div>` : ''}
            </div>
        </div>
    `
}

renderMessages()
