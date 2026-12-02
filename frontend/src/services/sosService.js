import API from "./api";
import { sendSOSEmail } from "./emailService";

/**
 * Trigger an SOS: logs it on the backend (creates an alert + dispatches SMS & email),
 * then synchronizes results. If EmailJS is configured, it also transmits from the browser,
 * while ensuring verified delivery status from the backend dispatcher.
 *
 * @returns {{ ok: boolean, sosResult: object|null, emailResults: Array, error?: string }}
 */
export async function triggerSOS({ user, latitude, longitude, zoneName, sosType = "other", auto = false }) {
  try {
    const res = await API.post("/api/alert/sos", {
      latitude,
      longitude,
      zone_name: zoneName || "SOS triggered",
      sos_type: sosType,
      auto,
    });

    const contacts = res.data.contacts || [];
    const backendEmailResults = res.data.email_results || [];

    const emailResults = [];
    for (const contact of contacts) {
      if (contact.email) {
        // Find matching backend dispatch result
        const backendMatch = backendEmailResults.find(
          (b) =>
            (b.email && b.email.toLowerCase() === contact.email.toLowerCase()) ||
            (b.contact && b.contact.toLowerCase() === contact.name.toLowerCase())
        );

        let emailSent = backendMatch ? !!backendMatch.sent : false;
        let isSimulated = backendMatch ? !!backendMatch.simulated : false;

        // Try browser-direct EmailJS if configured
        try {
          const emailRes = await sendSOSEmail(
            contact.email,
            contact.name,
            user?.name,
            latitude,
            longitude,
            zoneName || "SOS triggered",
            user?.phone,
            sosType
          );
          if (emailRes?.success) {
            emailSent = true;
            isSimulated = false;
          }
        } catch (emailErr) {
          console.warn(`Browser EmailJS fallback for ${contact.name}:`, emailErr);
        }

        emailResults.push({
          name: contact.name,
          email: contact.email,
          phone: contact.phone,
          success: emailSent,
          simulated: isSimulated,
          method: isSimulated ? "simulated" : "email",
        });
      } else {
        emailResults.push({
          name: contact.name,
          phone: contact.phone,
          success: false,
          simulated: false,
          method: "no-email",
        });
      }
    }

    return { ok: true, sosResult: res.data, emailResults };
  } catch (error) {
    console.error("SOS trigger failed:", error);
    return {
      ok: false,
      sosResult: null,
      emailResults: [],
      error: error.response?.data?.error || "SOS failed. Please call 100 directly.",
    };
  }
}

