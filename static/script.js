// State variables
let activeTab = 'detailed';
let availableGenres = [];
let availableLanguages = [];
let selectedGenres = new Set();
let selectedLanguages = new Set();

// On DOM load, fetch metadata and setup click listeners
document.addEventListener("DOMContentLoaded", () => {
    fetchMetadata();
    
    // Close dropdowns if clicked outside
    document.addEventListener("click", (e) => {
        if (!e.target.closest("#genre-multiselect")) {
            closeDropdown("genre-dropdown");
        }
        if (!e.target.closest("#lang-multiselect")) {
            closeDropdown("lang-dropdown");
        }
    });
});

// Switch between Detailed Search and Quick Recommend
function switchTab(tab) {
    activeTab = tab;
    
    // Update active state in tabs
    document.getElementById("tab-detailed").classList.toggle("active", tab === 'detailed');
    document.getElementById("tab-quick").classList.toggle("active", tab === 'quick');
    
    // Toggle fields container visibility
    const fieldsContainer = document.getElementById("detailed-fields-container");
    if (tab === 'quick') {
        fieldsContainer.classList.add("hidden");
    } else {
        fieldsContainer.classList.remove("hidden");
    }
}

// Fetch genres and languages from API
async function fetchMetadata() {
    try {
        const response = await fetch("/api/metadata");
        const data = await response.json();
        
        if (data.error) {
            console.error("Metadata error:", data.error);
            return;
        }
        
        availableGenres = data.genres;
        availableLanguages = data.languages;
        
        populateDropdown("genre-dropdown", availableGenres, "genre", selectedGenres, updateGenreText);
        populateDropdown("lang-dropdown", availableLanguages, "lang", selectedLanguages, updateLangText);
        
    } catch (err) {
        console.error("Error fetching metadata:", err);
    }
}

// Populate multi-select options
function populateDropdown(dropdownId, list, prefix, selectedSet, updateCallback) {
    const dropdown = document.getElementById(dropdownId);
    dropdown.innerHTML = "";
    
    list.forEach(item => {
        const label = document.createElement("label");
        label.className = "option-item";
        
        const checkbox = document.createElement("input");
        checkbox.type = "checkbox";
        checkbox.value = item;
        checkbox.id = `${prefix}-${item.replace(/\s+/g, '-').toLowerCase()}`;
        
        checkbox.addEventListener("change", (e) => {
            if (e.target.checked) {
                selectedSet.add(item);
            } else {
                selectedSet.delete(item);
            }
            updateCallback();
        });
        
        const span = document.createElement("span");
        span.textContent = item;
        
        label.appendChild(checkbox);
        label.appendChild(span);
        dropdown.appendChild(label);
    });
}

// Custom dropdown controls
function toggleDropdown(dropdownId) {
    // Close other dropdowns first
    const otherId = dropdownId === "genre-dropdown" ? "lang-dropdown" : "genre-dropdown";
    closeDropdown(otherId);
    
    const dropdown = document.getElementById(dropdownId);
    const container = dropdown.parentElement;
    
    dropdown.classList.toggle("hidden");
    container.classList.toggle("open", !dropdown.classList.contains("hidden"));
}

function closeDropdown(dropdownId) {
    const dropdown = document.getElementById(dropdownId);
    if (dropdown) {
        dropdown.classList.add("hidden");
        dropdown.parentElement.classList.remove("open");
    }
}

// Update selections display texts
function updateGenreText() {
    const textElement = document.getElementById("genre-selected-text");
    if (selectedGenres.size === 0) {
        textElement.textContent = "Select Genres...";
        textElement.style.color = "var(--text-secondary)";
    } else if (selectedGenres.size <= 2) {
        textElement.textContent = Array.from(selectedGenres).join(", ");
        textElement.style.color = "var(--text-primary)";
    } else {
        textElement.textContent = `${selectedGenres.size} Genres Selected`;
        textElement.style.color = "var(--text-primary)";
    }
}

function updateLangText() {
    const textElement = document.getElementById("lang-selected-text");
    if (selectedLanguages.size === 0) {
        textElement.textContent = "Select Languages...";
        textElement.style.color = "var(--text-secondary)";
    } else if (selectedLanguages.size <= 2) {
        textElement.textContent = Array.from(selectedLanguages).join(", ");
        textElement.style.color = "var(--text-primary)";
    } else {
        textElement.textContent = `${selectedLanguages.size} Languages Selected`;
        textElement.style.color = "var(--text-primary)";
    }
}

// Form Submission handler
async function submitForm(event) {
    event.preventDefault();
    
    const ageGroup = document.getElementById("age-group").value;
    if (!ageGroup) {
        alert("Please select your age group!");
        return;
    }
    
    // Hide old results, show loader
    document.getElementById("results-section").classList.add("hidden");
    document.getElementById("loader").classList.remove("hidden");
    
    // Construct request payload
    let payload = {
        age_group: ageGroup
    };
    
    if (activeTab === 'detailed') {
        payload.genres = Array.from(selectedGenres);
        payload.languages = Array.from(selectedLanguages);
        payload.preference = document.getElementById("preference").value;
        payload.algorithm = document.getElementById("algorithm").value;
    } else {
        payload.genres = [];
        payload.languages = [];
        payload.preference = "Both";
        payload.algorithm = "KNN"; // Fallback to popularity logic internally if fields empty
    }
    
    try {
        const response = await fetch("/api/recommend", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify(payload)
        });
        
        const data = await response.json();
        
        // Hide loader
        document.getElementById("loader").classList.add("hidden");
        
        if (data.error) {
            alert(`Error: ${data.error}`);
            return;
        }
        
        renderRecommendations(data.recommendations, data.algorithm_used);
        
    } catch (err) {
        document.getElementById("loader").classList.add("hidden");
        console.error("Submission error:", err);
        alert("An error occurred while generating recommendations. Please try again.");
    }
}

// Render recommendations into the grid
function renderRecommendations(list, algorithm) {
    const grid = document.getElementById("recommendations-grid");
    grid.innerHTML = "";
    
    // Update badge algorithm display
    const badge = document.getElementById("algo-badge-display");
    badge.textContent = algorithm === "KNN" ? "KNN Cosine Match" : (algorithm === "K-Means" ? "K-Means Clustering" : "Decision Tree Match");
    
    if (list.length === 0) {
        grid.innerHTML = `<div class="no-results"><p>No appropriate movies or series match your criteria. Try widening your preferences!</p></div>`;
    } else {
        list.forEach((item, index) => {
            const card = document.createElement("article");
            card.className = "movie-card";
            card.style.animationDelay = `${index * 100}ms`; // Stagger animation
            
            // Build genres & languages pills markup
            const genrePills = item.genres.map(g => `<span class="meta-pill genre-pill">${g}</span>`).join("");
            const langPills = item.languages.map(l => `<span class="meta-pill lang-pill">${l}</span>`).join("");
            
            // Build OTT platform badges markup
            const ottBadges = item.ott_platforms.map(platform => {
                const clean = platform.toLowerCase().trim();
                let cssClass = "ott-other";
                
                if (clean.includes("netflix")) cssClass = "ott-netflix";
                else if (clean.includes("prime") || clean.includes("amazon")) cssClass = "ott-prime";
                else if (clean.includes("hotstar") || clean.includes("disney")) cssClass = "ott-disney";
                else if (clean.includes("jiocinema") || clean.includes("jio")) cssClass = "ott-jiocinema";
                else if (clean.includes("sonyliv") || clean.includes("sony")) cssClass = "ott-sonyliv";
                else if (clean.includes("crunchyroll")) cssClass = "ott-crunchyroll";
                else if (clean.includes("youtube")) cssClass = "ott-youtube";
                else if (clean.includes("max") || clean.includes("hbo")) cssClass = "ott-max";
                
                return `<span class="ott-badge ${cssClass}">${platform}</span>`;
            }).join("");
            
            card.innerHTML = `
                <div class="card-top">
                    <h3 class="movie-title">${item.title}</h3>
                    <span class="type-badge ${item.type.toLowerCase()}">${item.type}</span>
                </div>
                <div class="card-meta">
                    ${genrePills}
                    ${langPills}
                </div>
                <div class="card-bottom">
                    <span class="ott-label"><i class="fa-solid fa-tv"></i> Watch on:</span>
                    <div class="ott-platforms">
                        ${ottBadges}
                    </div>
                </div>
            `;
            
            grid.appendChild(card);
        });
    }
    
    // Show results section
    const resultsSection = document.getElementById("results-section");
    resultsSection.classList.remove("hidden");
    
    // Smooth scroll to results
    resultsSection.scrollIntoView({ behavior: "smooth" });
}
