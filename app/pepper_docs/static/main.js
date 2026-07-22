/**
 * File defines the structure for a server request, handles the transition between the "Manger" and "Chat" tabs
 * and governs the display of the login modal.
 */

//console.log(location.host)
const baseUrl = location.host.includes("localhost") ? "http://localhost:8000" : `http://${location.hostname}:8000`

const loginModal = document.querySelector('#loginModal')
const spinner = document.querySelector('#loadSpinner')
const messageModal = document.querySelector('#messageModal')

const managerTab = document.querySelector('#managerTab')
const managerContent = document.querySelector('#managerContent')
const chatTab = document.querySelector('#chatTab')
const chatContent = document.querySelector('#chatContent')


let accessToken = null

if (accessToken == null) {
    showLoginModal()
}

function showLoginModal() {
    showModal(loginModal)
}

function hideLoginModal() {
    hideModal(loginModal)
}

function showSpinner() {
    showModal(spinner)
}

function hideSpinner() {
    hideModal(spinner)
}

function showMessageModal() {
    showModal(messageModal)
}

function hideMessageModal() {
    hideModal(messageModal)
}

function showModal(element) {
    element.classList.remove("modalHide")
    setTimeout(() => element.classList.add("modalShow"), 10)
}

function hideModal(element) {
    element.classList.remove("modalShow")
    setTimeout(() => element.classList.add("modalHide"), 400)
}


function setManager() {
    managerTab.classList.add('activeTab')
    managerContent.classList.add('activeTabContent')
    chatTab.classList.remove('activeTab')
    chatContent.classList.remove('activeTabContent')
}

function setChat() {
    managerTab.classList.remove('activeTab')
    managerContent.classList.remove('activeTabContent')
    chatTab.classList.add('activeTab')
    chatContent.classList.add('activeTabContent')
}

async function request(url, method, body, headers, long, onFinished) {

    if (long) {
        showSpinner()
    }

    try {
        const response = await fetch(url, {
            method,
            body,
            headers: {
                ...headers,
                Authorization: accessToken
            }
        });

        if (response.ok) {
            const responseJson = await response.json()
            onFinished(responseJson)
        } else {
            const responseJson = await response.json()
            alert("Error: " + responseJson.message)
        }
    } catch (error) {
        console.log(error)
        alert("Error: " + error)
    } finally {
        hideSpinner()
    }
}