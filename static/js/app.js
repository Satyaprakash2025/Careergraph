document.addEventListener("DOMContentLoaded", () => {

    // ==========================================
    // DOM ELEMENTS
    // ==========================================

    const skillInput =
        document.getElementById("skillInput");

    const addSkillBtn =
        document.getElementById("addSkillBtn");

    const selectedSkillsContainer =
        document.getElementById("selectedSkills");

    const findJobsBtn =
        document.getElementById("findJobsBtn");

    const jobsContainer =
        document.getElementById("jobsContainer");

    const emptyState =
        document.getElementById("emptyState");

    const viewAllJobsBtn =
        document.getElementById("viewAllJobsBtn");


    // ==========================================
    // SELECTED SKILLS
    // ==========================================

    let selectedSkills = [
        "Python",
        "Django"
    ];


    // ==========================================
    // RENDER SELECTED SKILLS
    // ==========================================

    function renderSkills() {

        selectedSkillsContainer.innerHTML = "";

        selectedSkills.forEach(skill => {

            const chip =
                document.createElement("button");

            chip.className =
                "skill-chip active";

            chip.textContent =
                `${skill} ×`;

            chip.addEventListener(
                "click",
                () => {

                    selectedSkills =
                        selectedSkills.filter(
                            item => item !== skill
                        );

                    renderSkills();

                    loadDashboardStats();
                }
            );

            selectedSkillsContainer.appendChild(
                chip
            );

        });
    }


    // ==========================================
    // ADD SKILL
    // ==========================================

    function addSkill() {

        const skill =
            skillInput.value.trim();

        if (!skill) {
            return;
        }

        const exists =
            selectedSkills.some(
                item =>
                    item.toLowerCase() ===
                    skill.toLowerCase()
            );

        if (!exists) {

            selectedSkills.push(skill);

        }

        skillInput.value = "";

        renderSkills();

        loadDashboardStats();
    }


    // ==========================================
    // ADD SKILL BUTTON
    // ==========================================

    if (addSkillBtn) {

        addSkillBtn.addEventListener(
            "click",
            addSkill
        );

    }


    // ==========================================
    // ENTER KEY FOR ADDING SKILL
    // ==========================================

    if (skillInput) {

        skillInput.addEventListener(
            "keypress",
            event => {

                if (event.key === "Enter") {

                    event.preventDefault();

                    addSkill();

                }

            }
        );

    }


    // ==========================================
    // FIND MATCHING JOBS
    // ==========================================

    if (findJobsBtn) {

        findJobsBtn.addEventListener(
            "click",
            async () => {

                if (selectedSkills.length === 0) {

                    alert(
                        "Please select at least one skill."
                    );

                    return;
                }


                // Disable button while loading

                findJobsBtn.disabled = true;

                findJobsBtn.textContent =
                    "Finding Jobs...";


                // Show loading state

                jobsContainer.innerHTML = `
                    <div class="loading-state">
                        <div class="loader"></div>
                        <p>
                            Searching your skill network...
                        </p>
                    </div>
                `;

                emptyState.style.display =
                    "none";


                try {

                    // Create query parameters

                    const params =
                        new URLSearchParams();


                    selectedSkills.forEach(
                        skill => {

                            params.append(
                                "skills",
                                skill
                            );

                        }
                    );


                    // Call Django API

                    const response =
                        await fetch(
                            `/api/matching-jobs/?${params.toString()}`
                        );


                    if (!response.ok) {

                        throw new Error(
                            "Failed to fetch matching jobs"
                        );

                    }


                    const data =
                        await response.json();


                    // Render jobs

                    renderJobs(
                        data.jobs
                    );


                    // Update dashboard

                    await loadDashboardStats();

                }
                catch (error) {

                    console.error(
                        "Matching jobs error:",
                        error
                    );


                    jobsContainer.innerHTML = `
                        <div class="error-state">
                            <h3>
                                Something went wrong
                            </h3>

                            <p>
                                We couldn't connect to
                                the CareerGraph database.
                                Please try again.
                            </p>
                        </div>
                    `;

                }
                finally {

                    findJobsBtn.disabled =
                        false;

                    findJobsBtn.textContent =
                        "Find Matching Jobs";

                }

            }
        );

    }


    // ==========================================
    // VIEW ALL JOBS BUTTON
    // ==========================================

    if (viewAllJobsBtn) {

        viewAllJobsBtn.addEventListener(
            "click",
            async () => {

                // Scroll to jobs section

                if (jobsContainer) {

                    jobsContainer.scrollIntoView({
                        behavior: "smooth",
                        block: "start"
                    });

                }


                // Automatically search
                // using selected skills

                if (
                    selectedSkills.length > 0 &&
                    findJobsBtn
                ) {

                    findJobsBtn.click();

                }

            }
        );

    }


    // ==========================================
    // RENDER JOB CARDS
    // ==========================================

    function renderJobs(jobs) {

        if (
            !jobs ||
            jobs.length === 0
        ) {

            jobsContainer.innerHTML = "";

            emptyState.style.display =
                "block";

            return;
        }


        emptyState.style.display =
            "none";

        jobsContainer.innerHTML = "";


        jobs.forEach(job => {

            const percentage =
                calculateMatchPercentage(
                    job.matching_skills,
                    job.total_required_skills
                );


            const card =
                document.createElement("div");


            card.className =
                "job-card";


            card.innerHTML = `
                <div class="job-card-header">

                    <div>

                        <span class="company-name">
                            ${escapeHTML(job.company)}
                        </span>

                        <h3>
                            ${escapeHTML(job.title)}
                        </h3>

                    </div>

                    <span class="match-score">
                        ${percentage}% Match
                    </span>

                </div>


                <div class="job-meta">

                    <span>
                        📍 ${escapeHTML(job.location)}
                    </span>

                    <span>
                        💼 ${escapeHTML(job.type)}
                    </span>

                    <span>
                        🔗
                        ${job.matching_skills}
                        skill(s) matched
                    </span>

                </div>
            `;


            jobsContainer.appendChild(card);

        });

    }


    // ==========================================
    // CALCULATE MATCH PERCENTAGE
    // ==========================================

    function calculateMatchPercentage(
        matchingSkills,
        totalRequiredSkills
    ) {

        if (!totalRequiredSkills) {

            return 0;

        }


        const percentage =
            (
                matchingSkills /
                totalRequiredSkills
            ) * 100;


        return Math.min(
            100,
            Math.round(percentage)
        );

    }


    // ==========================================
    // INITIAL RENDER
    // ==========================================

    renderSkills();

    loadDashboardStats();

    loadSkillNetwork();

});


// ==================================================
// GET CURRENT SELECTED SKILLS
// ==================================================

function getCurrentSelectedSkills() {

    const skillButtons =
        document.querySelectorAll(
            "#selectedSkills .skill-chip"
        );


    const skills = [];


    skillButtons.forEach(button => {

        const skill =
            button.textContent
                .replace("×", "")
                .trim();


        if (skill) {

            skills.push(skill);

        }

    });


    return skills;
}


// ==================================================
// LOAD DASHBOARD STATISTICS
// ==================================================

async function loadDashboardStats() {

    try {

        const selectedSkills =
            getCurrentSelectedSkills();


        const params =
            new URLSearchParams();


        selectedSkills.forEach(skill => {

            params.append(
                "skills",
                skill
            );

        });


        const response =
            await fetch(
                `/api/dashboard-stats/?${params.toString()}`
            );


        if (!response.ok) {

            throw new Error(
                "Failed to load dashboard statistics"
            );

        }


        const data =
            await response.json();


        // ------------------------------------------
        // Skills Connected
        // ------------------------------------------

        const skillsConnected =
            document.getElementById(
                "skillsConnected"
            );


        if (skillsConnected) {

            skillsConnected.textContent =
                data.skills_connected;

        }


        // ------------------------------------------
        // Matching Jobs
        // ------------------------------------------

        const matchingJobsCount =
            document.getElementById(
                "matchingJobsCount"
            );


        if (matchingJobsCount) {

            matchingJobsCount.textContent =
                data.matching_jobs;

        }


        // ------------------------------------------
        // Average Match
        // ------------------------------------------

        const averageMatch =
            document.getElementById(
                "averageMatch"
            );


        if (averageMatch) {

            averageMatch.textContent =
                `${data.average_match}%`;

        }


        // ------------------------------------------
        // Related Skills
        // ------------------------------------------

        const relatedSkillsCount =
            document.getElementById(
                "relatedSkillsCount"
            );


        if (relatedSkillsCount) {

            relatedSkillsCount.textContent =
                data.related_skills;

        }

    }
    catch (error) {

        console.error(
            "Dashboard statistics error:",
            error
        );

    }

}


// ==================================================
// LOAD SKILL NETWORK
// ==================================================

async function loadSkillNetwork() {

    const networkContainer =
        document.getElementById(
            "networkContainer"
        );


    if (!networkContainer) {

        return;

    }


    // Show loading state

    networkContainer.innerHTML = `
        <div class="loading-state">

            <div class="loader"></div>

            <p>
                Loading your skill network...
            </p>

        </div>
    `;


    try {

        const response =
            await fetch(
                "/api/skill-network/?candidate_id=candidate_1"
            );


        if (!response.ok) {

            throw new Error(
                "Failed to load skill network"
            );

        }


        const data =
            await response.json();


        renderSkillNetwork(
            data.network
        );

    }
    catch (error) {

        console.error(
            "Skill network error:",
            error
        );


        networkContainer.innerHTML = `
            <div class="error-state">

                <h3>
                    Unable to load skill network
                </h3>

                <p>
                    Please try again later.
                </p>

            </div>
        `;

    }

}


// ==================================================
// RENDER SKILL NETWORK
// ==================================================

function renderSkillNetwork(network) {

    const networkContainer =
        document.getElementById(
            "networkContainer"
        );


    if (
        !network ||
        network.length === 0
    ) {

        networkContainer.innerHTML = `
            <div class="empty-network">

                <h3>
                    No connections found
                </h3>

                <p>
                    No related skills or jobs were
                    discovered in your current
                    skill network.
                </p>

            </div>
        `;

        return;

    }


    networkContainer.innerHTML = "";


    network.forEach(item => {

        const networkItem =
            document.createElement("div");


        networkItem.className =
            "network-item";


        networkItem.innerHTML = `
            <div class="network-node candidate-skill">
                ${escapeHTML(item.skill)}
            </div>

            <div class="network-arrow">
                →
            </div>

            <div class="network-node related-skill">
                ${escapeHTML(item.related_skill)}
            </div>

            <div class="network-arrow">
                →
            </div>

            <div class="network-node job-node">
                ${escapeHTML(item.job)}
            </div>

            <div class="network-arrow">
                →
            </div>

            <div class="network-node company-node">
                ${escapeHTML(item.company)}
            </div>
        `;


        networkContainer.appendChild(
            networkItem
        );

    });

}


// ==================================================
// ESCAPE HTML
// ==================================================

function escapeHTML(value) {

    if (value === null || value === undefined) {

        return "";

    }


    const div =
        document.createElement("div");


    div.textContent =
        String(value);


    return div.innerHTML;

}