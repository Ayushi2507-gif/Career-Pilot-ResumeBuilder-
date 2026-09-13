const container = document.querySelector('.container');
const LoginLink = document.querySelector('.SignInLink');
const RegisterLink = document.querySelector('.SignUpLink');
const loginForm = document.getElementById('loginForm');
const registerForm = document.getElementById('registerForm');

// Toggle between the Login and Register panels (visual only).
RegisterLink.addEventListener('click', () => {
    container.classList.add('active');
});
LoginLink.addEventListener('click', () => {
    container.classList.remove('active');
});

// Completing either form lights up the button's RGB ring for a
// beat, then moves the user forward: index.html -> login.html -> choose.html
function goToChoose(e){
    e.preventDefault();
    const btn = e.target.querySelector('.btn');
    if (btn) btn.classList.add('is-active');
    setTimeout(() => { window.location.href = 'choose.html'; }, 380);
}

loginForm.addEventListener('submit', goToChoose);
registerForm.addEventListener('submit', goToChoose);
