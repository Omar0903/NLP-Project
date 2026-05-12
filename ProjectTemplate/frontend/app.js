document.addEventListener('DOMContentLoaded', () => {
    const form = document.getElementById('search-form');
    const input = document.getElementById('search-input');
    const topKInput = document.getElementById('top-k');
    const searchBtn = document.getElementById('search-btn');
    const loader = document.getElementById('loader');
    const errorMsg = document.getElementById('error-message');
    const resultsContainer = document.getElementById('results-container');
    const aiAnswer = document.getElementById('ai-answer');
    const cvCardsContainer = document.getElementById('cv-cards-container');
    
    // Modal elements
    const modal = document.getElementById('cv-modal');
    const closeModalBtn = document.getElementById('close-modal');
    const modalTitle = document.getElementById('modal-title');
    const modalText = document.getElementById('modal-text');

    // Make sure your FastAPI backend URL is correct
    // Usually it runs on port 8000
    const API_URL = 'http://127.0.0.1:8000/chat';

    form.addEventListener('submit', async (e) => {
        e.preventDefault();
        
        const query = input.value.trim();
        const top_k = parseInt(topKInput.value) || 3;

        if (!query) return;

        // Reset UI
        errorMsg.classList.add('hidden');
        resultsContainer.classList.add('hidden');
        loader.classList.remove('hidden');
        searchBtn.disabled = true;
        searchBtn.style.opacity = '0.7';

        try {
            const response = await fetch(API_URL, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({
                    query: query,
                    top_k: top_k
                })
            });

            if (!response.ok) {
                throw new Error(`Server error: ${response.status}`);
            }

            const data = await response.json();
            
            // Format the text slightly for better reading if needed
            let answerText = data.answer || "No insights could be generated.";
            aiAnswer.textContent = answerText;
            
            // Render CV cards
            cvCardsContainer.innerHTML = '';
            if (data.cvs && data.cvs.length > 0) {
                document.querySelector('.cv-matches-section').classList.remove('hidden');
                
                data.cvs.forEach(cv => {
                    // Create card element
                    const card = document.createElement('div');
                    card.className = 'cv-card';
                    
                    card.innerHTML = `
                        <div class="cv-card-header">
                            <div class="cv-icon">
                                <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"></path><polyline points="14 2 14 8 20 8"></polyline><line x1="16" y1="13" x2="8" y2="13"></line><line x1="16" y1="17" x2="8" y2="17"></line><polyline points="10 9 9 9 8 9"></polyline></svg>
                            </div>
                            <div class="cv-filename">${cv.filename.replace('.pdf', '').replace('.docx', '')}</div>
                        </div>
                        <div class="cv-snippet">
                            ${cv.snippet.substring(0, 200)}...
                        </div>
                        <div class="cv-footer">
                            <button class="view-cv-btn">View Extracted Info</button>
                        </div>
                    `;
                    
                    // Add click event to open modal
                    const viewBtn = card.querySelector('.view-cv-btn');
                    viewBtn.addEventListener('click', () => {
                        modalTitle.textContent = `Resume Details: ${cv.filename}`;
                        modalText.textContent = cv.snippet; // Display the matched text from the vector store
                        modal.classList.remove('hidden');
                        document.body.style.overflow = 'hidden'; // Prevent background scrolling
                    });
                    
                    cvCardsContainer.appendChild(card);
                });
            } else {
                document.querySelector('.cv-matches-section').classList.add('hidden');
            }
            
            // Show results
            loader.classList.add('hidden');
            resultsContainer.classList.remove('hidden');

        } catch (error) {
            console.error("Error fetching matches:", error);
            loader.classList.add('hidden');
            errorMsg.textContent = `Failed to connect to the backend API. Ensure the FastAPI server is running. (${error.message})`;
            errorMsg.classList.remove('hidden');
        } finally {
            searchBtn.disabled = false;
            searchBtn.style.opacity = '1';
        }
    });

    // Evaluate logic
    const evalBtn = document.getElementById('evaluate-btn');
    const evalResultsContainer = document.getElementById('evaluation-results');
    
    if (evalBtn) {
        evalBtn.addEventListener('click', async () => {
            const top_k = parseInt(topKInput.value) || 3;
            evalBtn.disabled = true;
            evalBtn.style.opacity = '0.7';
            evalBtn.querySelector('.btn-text').textContent = "Evaluating...";
            
            try {
                const response = await fetch('http://127.0.0.1:8000/evaluate', {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json',
                    },
                    body: JSON.stringify({
                        top_k: top_k
                    })
                });

                if (!response.ok) {
                    throw new Error(`Server error: ${response.status}`);
                }

                const data = await response.json();
                
                document.getElementById('eval-total-queries').textContent = data.metrics.total_queries;
                document.getElementById('eval-hit-rate').textContent = data.metrics.hit_rate.toFixed(1);
                document.getElementById('eval-mrr').textContent = data.metrics.mrr.toFixed(2);
                
                evalResultsContainer.classList.remove('hidden');
            } catch (error) {
                console.error("Error evaluating:", error);
                alert("Failed to run evaluation. Is the backend running?");
            } finally {
                evalBtn.disabled = false;
                evalBtn.style.opacity = '1';
                evalBtn.querySelector('.btn-text').textContent = "Evaluate Model Accuracy";
            }
        });
    }

    // Close modal logic
    closeModalBtn.addEventListener('click', () => {
        modal.classList.add('hidden');
        document.body.style.overflow = 'auto';
    });

    // Close modal if clicked outside of it
    modal.addEventListener('click', (e) => {
        if (e.target === modal) {
            modal.classList.add('hidden');
            document.body.style.overflow = 'auto';
        }
    });
});
