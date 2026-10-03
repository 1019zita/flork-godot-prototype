import "./styles.css";
import { FlorkPetApp } from "./app/flork-pet-app";

window.addEventListener("DOMContentLoaded", () => {
  void new FlorkPetApp().start().catch((error) => {
    console.error("[app] Startup failed", error);
    const fatalError = document.querySelector<HTMLElement>("#fatal-error");
    if (fatalError) {
      fatalError.hidden = false;
      fatalError.textContent = `FlorkPet startup failed: ${String(error)}`;
    }
  });
});
