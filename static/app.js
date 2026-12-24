// Demo account filler on the login page (offline, no external requests).
document.querySelectorAll(".demo").forEach(function (btn) {
  btn.addEventListener("click", function () {
    var email = document.querySelector('input[name="email"]');
    var password = document.querySelector('input[name="password"]');
    if (email) email.value = btn.dataset.email;
    if (password) password.value = btn.dataset.password;
  });
});
