/**
 * Entry point for FoxESS Smort Energy Card.
 */

import { CARD_VERSION } from "./constants.js";
import { FoxessSmortEnergyCard } from "./card.js";
import { FoxessSmortEnergyCardEditor } from "./editor.js";

export { CARD_VERSION, FoxessSmortEnergyCard, FoxessSmortEnergyCardEditor };

if (!customElements.get("foxess-smort-energy-card")) {
  customElements.define("foxess-smort-energy-card", FoxessSmortEnergyCard);
}

if (!customElements.get("foxess-smort-energy-card-editor")) {
  customElements.define("foxess-smort-energy-card-editor", FoxessSmortEnergyCardEditor);
}

window.customCards = window.customCards || [];
if (!window.customCards.some((c) => c.type === "foxess-smort-energy-card")) {
  window.customCards.push({
    type: "foxess-smort-energy-card",
    name: "FoxESS Smort Energy Card",
    description: "Interactive 24h solar, RCE price & G12w battery scheduler card for FoxESS inverters.",
    preview: true,
    documentationURL: "https://github.com/kujbol/foxess_smort_energy_manager",
  });
}

console.info(
  `%c FOXESS-SMORT-ENERGY-CARD %c v${CARD_VERSION} `,
  "color: white; background: #2563eb; font-weight: 700; border-radius: 3px 0 0 3px;",
  "color: #60a5fa; background: #1e293b; font-weight: 700; border-radius: 0 3px 3px 0;"
);
