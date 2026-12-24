(() => {
    const modal = document.querySelector("[data-certificate-modal]");
    if (!modal) {
        return;
    }

    const preview = modal.querySelector("[data-certificate-preview]");
    const modalTitle = modal.querySelector("[data-certificate-modal-title]");
    const closeButton = modal.querySelector("[data-certificate-close]");

    document.querySelectorAll("[data-certificate-open]").forEach((certificate) => {
        certificate.addEventListener("click", () => {
            preview.src = certificate.dataset.certificateSrc;
            preview.alt = certificate.dataset.certificateTitle;
            modalTitle.textContent = certificate.dataset.certificateTitle;
            modal.showModal();
        });
    });

    closeButton.addEventListener("click", () => modal.close());

    modal.addEventListener("click", (event) => {
        if (event.target === modal) {
            modal.close();
        }
    });

    modal.addEventListener("close", () => {
        preview.removeAttribute("src");
        preview.alt = "";
        modalTitle.textContent = "";
    });
})();
