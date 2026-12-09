// validate that the password has to be 6+ characters
function validatePassword(){
    const password = document.querySelector('input[name="password"]').value
    if(password.length<6){
        alert("Password must at least be 6+ characters")
        return false
    }

    return true
}