import "./styles.css";
import { PhysicsFeelPrototype } from "./prototype-app";

window.addEventListener("DOMContentLoaded", () => {
  void new PhysicsFeelPrototype().start().catch((error) => {
    console.error("[prototype] Startup failed", error);
    const fatalError = document.querySelector<HTMLElement>("#fatal-error");
    if (fatalError) {
      fatalError.hidden = false;
      fatalError.textContent = `Prototype startup failed: ${String(error)}`;
    }
  });
});
