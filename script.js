
function searchSkills() {

    // Get the text entered by the user
    const searchInput = document
        .getElementById("skillSearch")
        .value.toLowerCase()
        .trim();

    // Get all skill cards
    const skillCards = document.querySelectorAll(".skill-card");

    // Check every skill card
    skillCards.forEach(function(card) {

        const skillName = card
            .querySelector("h2")
            .textContent
            .toLowerCase();

        const category = card
            .querySelector("span")
            .textContent
            .toLowerCase();

        // Show matching cards and hide others
        if (skillName.includes(searchInput) ||
            category.includes(searchInput)) {

            card.style.display = "block";

        } else {

            card.style.display = "none";

        }

    });

}
