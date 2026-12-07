document.addEventListener("DOMContentLoaded", () => {
  for (const button of document.querySelectorAll("[data-copy-text]")) {
    button.addEventListener("click", () => {
      const text = button.getAttribute("data-copy-text");
      if (text && navigator.clipboard) {
        navigator.clipboard.writeText(text);
      }
    });
  }
});
