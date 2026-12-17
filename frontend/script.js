// Mobile Navigation Toggle
const menuToggle = document.getElementById("menuToggle");
const navLinks = document.getElementById("navLinks");

if (menuToggle && navLinks) {
  menuToggle.addEventListener("click", () => {
    navLinks.classList.toggle("open");
  });

  navLinks.querySelectorAll("a").forEach((link) => {
    link.addEventListener("click", () => navLinks.classList.remove("open"));
  });
}

// Active Nav Link on Scroll
const sections = document.querySelectorAll("section[id]");
const navAnchors = document.querySelectorAll(".nav-links a");

window.addEventListener("scroll", () => {
  const scrollPos = window.scrollY + 120;
  sections.forEach((section) => {
    const top = section.offsetTop;
    const height = section.offsetHeight;
    const id = section.getAttribute("id");

    if (scrollPos >= top && scrollPos < top + height) {
      navAnchors.forEach((a) => {
        a.classList.toggle("active", a.getAttribute("href") === `#${id}`);
      });
    }
  });
});

// Contact Form -> FastAPI POST /api/contact
const contactForm = document.getElementById("contactForm");
const contactStatus = document.getElementById("contactStatus");
const contactSubmitBtn = document.getElementById("contactSubmitBtn");

if (contactForm) {
  contactForm.addEventListener("submit", async (event) => {
    event.preventDefault();
    contactStatus.textContent = "";

    const formData = new FormData(contactForm);
    const payload = {
      name: formData.get("name")?.toString().trim(),
      email: formData.get("email")?.toString().trim(),
      subject: formData.get("subject")?.toString().trim(),
      message: formData.get("message")?.toString().trim(),
    };

    if (!payload.name || !payload.email || !payload.subject || !payload.message) {
      contactStatus.textContent = "Please fill in all fields before sending.";
      return;
    }

    contactSubmitBtn.disabled = true;
    contactSubmitBtn.textContent = "Sending...";

    try {
      const response = await fetch("/api/contact", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload),
      });

      const data = await response.json();

      if (!response.ok) {
        throw new Error(data.detail || "Could not send message. Please check your inputs.");
      }

      contactStatus.textContent = data.message || "Message sent successfully.";
      contactForm.reset();
    } catch (error) {
      contactStatus.textContent = error.message || "Network error. Ensure FastAPI is running.";
    } finally {
      contactSubmitBtn.disabled = false;
      contactSubmitBtn.textContent = "Send Message →";
    }
  });
}

// Newsletter Form -> FastAPI POST /api/subscribe
const subscribeForm = document.getElementById("subscribeForm");
const subscribeStatus = document.getElementById("subscribeStatus");

if (subscribeForm) {
  subscribeForm.addEventListener("submit", async (event) => {
    event.preventDefault();
    subscribeStatus.textContent = "";

    const email = new FormData(subscribeForm).get("email")?.toString().trim();
    if (!email) return;

    try {
      const response = await fetch("/api/subscribe", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ email }),
      });

      const data = await response.json();
      if (!response.ok) {
        throw new Error(data.detail || "Please enter a valid email address.");
      }

      subscribeStatus.textContent = data.message;
      subscribeForm.reset();
    } catch (error) {
      subscribeStatus.textContent = error.message;
    }
  });
}