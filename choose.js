const container = document.querySelector('.container');
const buttons = document.querySelectorAll('.btn[data-role]');

// Adding .active is what triggers the fade/slide-in defined in
// choose.css (same --D delay trick used on the sign-in page).
window.addEventListener('DOMContentLoaded', () => {
    setTimeout(() => container.classList.add('active'), 50);
});

buttons.forEach((btn) => {
    btn.addEventListener('click', () => {
        const role = btn.dataset.role;
        // light up the RGB ring for a beat before moving on
        btn.classList.add('is-active');
        setTimeout(() => {
            window.location.href = "chat.html";
        }, 380);
    });
});
