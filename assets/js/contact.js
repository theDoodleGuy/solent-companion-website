// Sends the contact form without leaving the page. Without JavaScript it still posts, and gets a small page back.
const form = document.getElementById("contact-form");
const note = document.getElementById("contact-note");
const button = form.querySelector("button");
const SAY = {
  sent: "Thanks, your message is on its way. I'll reply by email.",
  message: "There's no message yet. Please write one.",
  email: "Please check your email address. It should look like name@example.com.",
  failed: "Sorry, that didn't send. Your message is still here, so try again, or write to hello@solentcompanion.com.",
};
const say = (key) => {
  for (const field of [form.message, form.email]) field.removeAttribute("aria-invalid");
  note.textContent = SAY[key];
  note.hidden = false;
  if (form[key]) {
    form[key].setAttribute("aria-invalid", "true");
    form[key].focus();
  }
};
form.noValidate = true;
form.addEventListener("submit", async (event) => {
  event.preventDefault();
  if (!form.message.value.trim()) return say("message");
  if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(form.email.value.trim())) return say("email");
  button.disabled = true;
  button.textContent = "Sending…";
  let result = "failed";
  try {
    const reply = await fetch(form.action, { method: "POST", body: new FormData(form), headers: { Accept: "application/json" } });
    result = (await reply.json()).result;
  } catch {
    // No signal, or the service is down: say it didn't send.
  }
  button.disabled = false;
  button.textContent = "Send";
  if (result === "sent") form.reset();
  say(SAY[result] ? result : "failed");
});
