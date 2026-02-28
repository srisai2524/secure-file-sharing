// This will later connect to backend APIs

document.getElementById("loginForm")?.addEventListener("submit", (e) => {
  e.preventDefault();
  alert("Login button clicked (Backend integration pending)");
  window.location.href = "dashboard.html";
});

document.getElementById("registerForm")?.addEventListener("submit", (e) => {
  e.preventDefault();
  alert("Register successful (Backend integration pending)");
  window.location.href = "login.html";
});

function logout(){
  alert("Logged out");
  window.location.href = "login.html";
}