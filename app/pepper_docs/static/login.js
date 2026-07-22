/**
 * This file contains the login-request for authentication.
 * Authentication is necessary for uploading and deleting files.
 */

async function login(event) {
    event.preventDefault();

    const form = event.target
    const formData = new FormData(form);
    const urlEncodedData = new URLSearchParams(formData).toString();

    await request('/login', 'POST', urlEncodedData, {'Content-Type': 'application/x-www-form-urlencoded'}, false,
        async data => {
            accessToken = `Bearer ${data.access_token}`
            hideLoginModal()
            await loadFiles()
        })
}