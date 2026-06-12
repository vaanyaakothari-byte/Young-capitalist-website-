document.addEventListener('DOMContentLoaded', () => {
    // Interactive Metric Cards Toggle
    const metricCards = document.querySelectorAll('.metric-card');
    metricCards.forEach(card => {
        card.addEventListener('click', () => {
            const targetId = card.getAttribute('data-target');
            if (targetId) {
                const target = document.getElementById(targetId);
                if (target) {
                    // Hide all other explainers
                    const allExplainers = document.querySelectorAll('.metrics-explainer');
                    allExplainers.forEach(exp => {
                        if (exp.id !== targetId) {
                            exp.style.display = 'none';
                        }
                    });
                    
                    // Toggle the clicked one
                    if (target.style.display === 'none' || target.style.display === '') {
                        target.style.display = 'block';
                        target.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
                    } else {
                        target.style.display = 'none';
                    }
                }
            }
        });
    });

    // Dictionary Tooltips (Contextual Glossary Highlighting)
    fetch('/dictionary/api/')
        .then(response => response.json())
        .then(data => {
            const terms = data.terms;
            if (!terms || terms.length === 0) return;
            
            const targetElements = document.querySelectorAll('.cause-effect-box p, .metrics-explainer p, .challenge-description, .card p:not(.no-highlight)');
            
            // Sort terms by length descending to prevent partial match bugs (e.g. "Interest" vs "Interest Rate")
            terms.sort((a, b) => b.term.length - a.term.length);
            
            targetElements.forEach(el => {
                // Skip if element has already been processed or is inside a highlight
                if (el.classList.contains('highlight-processed')) return;
                
                let html = el.innerHTML;
                terms.forEach(termObj => {
                    // Use a negative lookahead to prevent matching terms already wrapped in a tag
                    // Specially prevent matching inside existing <span class="glossary-highlight">
                    const escapedTerm = termObj.term.replace(/[.*+?^${}()|[\]\\]/g, '\\$&');
                    const regex = new RegExp(`(?<!<[^>]*)\\b(${escapedTerm})\\b(?![^<]*>)`, 'gi');
                    
                    html = html.replace(regex, (match) => {
                        return `<span class="glossary-highlight" title="${termObj.definition.replace(/"/g, '&quot;')}" style="border-bottom: 2px dotted var(--emerald); cursor: help; font-weight: 600; color: var(--emerald-dark);">${match}</span>`;
                    });
                });
                el.innerHTML = html;
                el.classList.add('highlight-processed');
            });
        })
        .catch(err => console.error("Glossary highlight fetch failed:", err));
});
