"use strict";

(() => {
    const featuredContainer =
        document.getElementById("featured-projects");

    const allProjectsContainer =
        document.getElementById("all-projects");

    if (!featuredContainer && !allProjectsContainer) {
        return;
    }

    function createElement(tag, className, text) {
        const element = document.createElement(tag);

        if (className) {
            element.className = className;
        }

        if (text !== undefined) {
            element.textContent = text;
        }

        return element;
    }

    function validProjectId(id) {
        return typeof id === "string" &&
            /^[a-z0-9]+(?:-[a-z0-9]+)*$/.test(id);
    }

    function safeRepositoryUrl(value) {
        try {
            const url = new URL(value);

            if (
                url.protocol === "https:" &&
                url.hostname === "github.com" &&
                !url.username &&
                !url.password &&
                !url.port &&
                !url.search &&
                !url.hash &&
                /^\/[a-zA-Z0-9_.-]+\/[a-zA-Z0-9_.-]+\/?$/.test(
                    url.pathname
                )
            ) {
                return url.href;
            }
        } catch {
            return null;
        }

        return null;
    }

    function safeImagePath(value) {
        if (
            typeof value === "string" &&
            /^\/assets\/images\/[a-zA-Z0-9_-]+\.(svg|png|webp|jpg)$/.test(value)
        ) {
            return value;
        }

        return null;
    }

    function projectNumber(index) {
        return String(index + 1).padStart(2, "0");
    }

    function showState(container, message, state) {
        const paragraph = createElement(
            "p",
            "content-state",
            message
        );

        paragraph.dataset.state = state;
        paragraph.setAttribute("role", "status");

        container.replaceChildren(paragraph);
        container.setAttribute("aria-busy", "false");
    }

    function renderFeatured(projects) {
        const featured = projects.filter(
            project => project.featured === true
        );

        if (featured.length === 0) {
            showState(
                featuredContainer,
                "No featured projects available.",
                "empty"
            );

            return;
        }

        const fragment = document.createDocumentFragment();

        featured.forEach(project => {
            const row = createElement("a", "project-row");

            row.href = `/projects.html#${project.id}`;

            const number = createElement(
                "span",
                "project-number",
                projectNumber(projects.indexOf(project))
            );

            const information = createElement("div");

            const title = createElement(
                "div",
                "project-row-title",
                project.title
            );

            const subtitle = createElement(
                "div",
                "technical-label",
                project.subtitle
            );

            const arrow = createElement(
                "span",
                "project-arrow",
                "↗"
            );

            arrow.setAttribute("aria-hidden", "true");

            information.append(title, subtitle);
            row.append(number, information, arrow);
            fragment.append(row);
        });

        featuredContainer.replaceChildren(fragment);
        featuredContainer.setAttribute("aria-busy", "false");
    }

    function renderProject(project, index) {
        const article = createElement(
            "article",
            "project-entry"
        );

        article.id = project.id;

        const header = createElement(
            "div",
            "project-entry-header"
        );

        const number = createElement(
            "span",
            "project-number",
            projectNumber(index)
        );

        const heading = createElement("div");

        const title = createElement(
            "h2",
            null,
            project.title
        );

        const subtitle = createElement(
            "p",
            "project-category",
            project.subtitle
        );

        const category = createElement(
            "p",
            "technical-label",
            project.category
        );

        const status = createElement(
            "span",
            "status-label",
            project.status
        );

        status.dataset.state =
            project.status === "Completed"
                ? "healthy"
                : "pending";

        heading.append(title, subtitle, category, status);
        header.append(number, heading);

        const content = createElement(
            "div",
            "project-content"
        );

        const information = createElement("div");

        const description = createElement(
            "p",
            "project-description",
            project.description
        );

        const highlights = createElement(
            "ul",
            "project-details"
        );

        project.highlights.forEach(highlight => {
            highlights.append(
                createElement("li", null, highlight)
            );
        });

        const tags = createElement("ul", "tags");

        tags.setAttribute("aria-label", "Technologies used");

        project.technologies.forEach(technology => {
            tags.append(
                createElement("li", "tag", technology)
            );
        });

        const links = createElement(
            "div",
            "project-links"
        );

        const repository = safeRepositoryUrl(
            project.repository
        );

        if (repository && project.repositoryPublic === true) {
            const link = createElement(
                "a",
                "text-link",
                "View GitHub repository ↗"
            );

            link.href = repository;
            link.target = "_blank";
            link.rel = "noopener noreferrer";

            links.append(link);

        } else if (repository) {
            links.append(
                createElement(
                    "span",
                    "technical-label",
                    "Repository currently private"
                )
            );
        }

        information.append(
            description,
            highlights,
            tags,
            links
        );

        content.append(information);

        const imagePath = safeImagePath(project.image);

        if (imagePath) {
            const figure = createElement(
                "figure",
                "project-figure"
            );

            const imageLink = createElement("a");

            imageLink.href = imagePath;
            imageLink.target = "_blank";
            imageLink.rel = "noopener noreferrer";

            imageLink.setAttribute(
                "aria-label",
                `Open ${project.title} architecture diagram`
            );

            const image = createElement("img");

            image.alt = project.imageAlt;
            image.loading = "lazy";
            image.decoding = "async";

            const caption = createElement(
                "figcaption",
                null,
                project.imageCaption
            );

            image.addEventListener("error", () => {
                imageLink.replaceWith(
                    createElement(
                        "p",
                        "content-state",
                        "Architecture diagram currently unavailable."
                    )
                );

                caption.hidden = true;
            }, { once: true });

            image.src = imagePath;

            imageLink.append(image);
            figure.append(imageLink, caption);
            content.append(figure);
        }

        article.append(header, content);

        return article;
    }

    function renderAll(projects) {
        if (projects.length === 0) {
            showState(
                allProjectsContainer,
                "No projects available.",
                "empty"
            );

            return;
        }

        const fragment = document.createDocumentFragment();

        projects.forEach((project, index) => {
            fragment.append(renderProject(project, index));
        });

        allProjectsContainer.replaceChildren(fragment);
        allProjectsContainer.setAttribute("aria-busy", "false");

        const requestedId = window.location.hash.slice(1);

        if (validProjectId(requestedId)) {
            const target = document.getElementById(requestedId);

            if (target) {
                target.scrollIntoView();
            }
        }
    }

    function validateProjects(projects) {
        if (!Array.isArray(projects)) {
            throw new Error("Invalid project data");
        }

        const ids = new Set();

        const stringFields = [
            "id",
            "title",
            "subtitle",
            "category",
            "status",
            "description",
            "repository",
            "image",
            "imageAlt",
            "imageCaption"
        ];

        for (const project of projects) {
            if (!project || typeof project !== "object") {
                throw new Error("Invalid project");
            }

            if (
                !stringFields.every(
                    field => typeof project[field] === "string"
                ) ||
                !validProjectId(project.id) ||
                ids.has(project.id) ||
                typeof project.featured !== "boolean" ||
                typeof project.repositoryPublic !== "boolean" ||
                !Array.isArray(project.highlights) ||
                !Array.isArray(project.technologies) ||
                !project.highlights.every(
                    value => typeof value === "string"
                ) ||
                !project.technologies.every(
                    value => typeof value === "string"
                )
            ) {
                throw new Error("Invalid project structure");
            }

            ids.add(project.id);
        }

        return projects;
    }

    async function loadProjects() {
        try {
            const response = await fetch(
                "/data/projects.json",
                {
                    credentials: "same-origin",
                    signal: AbortSignal.timeout(8000)
                }
            );

            if (!response.ok) {
                throw new Error("Project request failed");
            }

            const projects = validateProjects(
                await response.json()
            );

            if (featuredContainer) {
                renderFeatured(projects);
            }

            if (allProjectsContainer) {
                renderAll(projects);
            }

        } catch (error) {
            console.error("Unable to load project data:", error);

            const message =
                "Projects could not be loaded. Please refresh the page.";

            if (featuredContainer) {
                showState(featuredContainer, message, "error");
            }

            if (allProjectsContainer) {
                showState(allProjectsContainer, message, "error");
            }
        }
    }

    loadProjects();
})();
