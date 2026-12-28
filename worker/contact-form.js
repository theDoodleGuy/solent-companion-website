// Cloudflare Worker: receives the contact form from solentcompanion.com and emails it to the owner.
// Set up in the Cloudflare dashboard: see "The contact form" in README.md. It needs
//   SEND  a "Send email" binding
//   TO    a secret: the owner's own address, verified in Email Routing. Never write it in this file: the repo is public.
// Nothing is stored: a message only travels in the email.
import { EmailMessage } from "cloudflare:email";

const FROM = "contact@solentcompanion.com";
const SITE = "https://solentcompanion.com";
const ORIGINS = [SITE, "https://www.solentcompanion.com"];
const HELLO = "hello@solentcompanion.com";

const line = (v, max) => String(v ?? "").replace(/[\r\n]+/g, " ").trim().slice(0, max);

// One plain address only: it goes in the Reply-To line.
const EMAIL = /^[!-~]+@[!-~]+\.[!-~]+$/;
const isEmail = (v) => EMAIL.test(v) && !/[<>",;:()\\[\]]/.test(v) && v.split("@").length === 2;

const page = (title, text, status) =>
  new Response(
    `<!doctype html><html lang="en-GB"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>${title}</title><link rel="stylesheet" href="${SITE}/assets/css/site.css"><main class="wrap prose"><h1>${title}</h1>
<p>${text}</p><p><a href="${SITE}/#contact">Back to Solent Companion</a></p></main></html>`,
    { status, headers: { "content-type": "text/html; charset=utf-8" } }
  );

const ANSWERS = {
  sent: [200, "Thanks, your message is on its way", "I'll reply by email."],
  message: [400, "There's no message yet", "Please go back and write one."],
  email: [400, "Please check your email address", "It should look like name@example.com. Please go back and check it."],
  failed: [500, "Sorry, that didn't send", `Please try again in a few minutes, or write to <a href="mailto:${HELLO}">${HELLO}</a>.`],
};

// The page's script asks for JSON and shows the answer itself. Without JavaScript, people get a small page.
const answer = (request, key) => {
  const [status, title, text] = ANSWERS[key];
  if (!(request.headers.get("Accept") || "").includes("application/json")) return page(title, text, status);
  const headers = { "content-type": "application/json", Vary: "Origin" };
  const origin = request.headers.get("Origin");
  if (ORIGINS.includes(origin)) headers["Access-Control-Allow-Origin"] = origin;
  return new Response(JSON.stringify({ result: key }), { status, headers });
};

export default {
  async fetch(request, env) {
    if (request.method !== "POST") return Response.redirect(`${SITE}/#contact`, 303);
    const origin = request.headers.get("Origin");
    if (origin && !ORIGINS.includes(origin)) return new Response("Forbidden", { status: 403 });

    let form;
    try {
      form = await request.formData();
    } catch {
      return answer(request, "failed");
    }
    // People never see this field, so anything in it came from a robot.
    if (line(form.get("company"), 10)) return answer(request, "sent");

    const message = String(form.get("message") ?? "").trim().slice(0, 4000);
    const email = line(form.get("email"), 200);
    const phone = line(form.get("phone"), 100);
    if (!message) return answer(request, "message");
    if (!isEmail(email)) return answer(request, "email");

    const text = [
      message.replace(/\r?\n/g, "\r\n"),
      "",
      "--",
      `From: ${email}`,
      `Phone: ${phone || "(not given)"}`,
      "Sent from the form on solentcompanion.com. Press reply to answer them.",
    ].join("\r\n");
    const raw = [
      `From: Solent Companion website <${FROM}>`,
      `To: ${env.TO}`,
      `Reply-To: ${email}`,
      "Subject: Message from the Solent Companion website",
      `Message-ID: <${crypto.randomUUID()}@solentcompanion.com>`,
      `Date: ${new Date().toUTCString().replace("GMT", "+0000")}`,
      "MIME-Version: 1.0",
      "Content-Type: text/plain; charset=utf-8",
      "Content-Transfer-Encoding: 8bit",
      "",
      text,
    ].join("\r\n");

    try {
      await env.SEND.send(new EmailMessage(FROM, env.TO, raw));
    } catch (error) {
      console.error("send failed", error);
      return answer(request, "failed");
    }
    return answer(request, "sent");
  },
};
