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
});
