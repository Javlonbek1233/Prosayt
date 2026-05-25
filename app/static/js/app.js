const cursor = document.getElementById("custom-cursor");
let activeTheme = localStorage.getItem("oceannexus_theme") || "dark";

function setTheme(theme) {
  if (theme === "light") {
    document.documentElement.classList.remove("dark");
    document.body.style.background = "#f8fafc";
  } else {
    document.documentElement.classList.add("dark");
    document.body.style.background = "radial-gradient(circle at top left, rgba(56, 189, 248, 0.18), transparent 30%), radial-gradient(circle at bottom right, rgba(125, 211, 252, 0.15), transparent 25%), #020617";
  }
  localStorage.setItem("oceannexus_theme", theme);
}

window.addEventListener("mousemove", (event) => {
  cursor.style.transform = `translate(${event.clientX}px, ${event.clientY}px)`;
});

window.addEventListener("mousedown", () => {
  cursor.style.transform += " scale(0.8)";
});

window.addEventListener("mouseup", () => {
  cursor.style.transform = cursor.style.transform.replace(" scale(0.8)", "");
});

const themeToggle = document.getElementById("theme-toggle");
if (themeToggle) {
  themeToggle.addEventListener("click", () => {
    activeTheme = activeTheme === "dark" ? "light" : "dark";
    setTheme(activeTheme);
  });
}
setTheme(activeTheme);

function animateOnScroll() {
  document.querySelectorAll(".glass-card, .rounded-[2rem], .glass-card").forEach((element) => {
    const rect = element.getBoundingClientRect();
    if (rect.top < window.innerHeight - 120) {
      element.classList.add("opacity-100", "translate-y-0");
    }
  });
}

window.addEventListener("scroll", animateOnScroll);
window.addEventListener("load", animateOnScroll);

const loginForm = document.getElementById("login-form");
if (loginForm) {
  loginForm.addEventListener("submit", async (event) => {
    event.preventDefault();
    const formData = new FormData(loginForm);
    const response = await fetch("/api/auth/login", {
      method: "POST",
      body: formData,
    });
    if (response.ok) {
      const data = await response.json();
      localStorage.setItem("oceannexus_token", data.access_token);
      window.location.href = "/dashboard";
    } else {
      const error = await response.json();
      alert(error.detail || "Login failed");
    }
  });
}

const registerForm = document.getElementById("register-form");
if (registerForm) {
  registerForm.addEventListener("submit", async (event) => {
    event.preventDefault();
    const formData = new FormData(registerForm);
    const payload = {
      full_name: formData.get("full_name"),
      email: formData.get("email"),
      password: formData.get("password"),
    };
    const response = await fetch("/api/auth/register", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    });
    if (response.ok) {
      alert("Registration successful. Check your email for verification.");
      window.location.href = "/login";
    } else {
      const error = await response.json();
      alert(error.detail || "Registration failed");
    }
  });
}

const contactForm = document.getElementById("contact-form");
if (contactForm) {
  contactForm.addEventListener("submit", (event) => {
    event.preventDefault();
    alert("Message sent! Our team will contact you soon.");
    contactForm.reset();
  });
}

const socket = new WebSocket(`ws://${window.location.host}/ws/notifications`);
socket.addEventListener("message", (event) => {
  console.log("Real-time notification:", event.data);
});
