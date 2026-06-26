// Live Machine Learning review checker (real-time feedback for review authoring)

document.addEventListener('DOMContentLoaded', () => {
    const reviewTextArea = document.getElementById('review_text');
    const checkStatusDiv = document.getElementById('review-checker-status');
    
    if (reviewTextArea && checkStatusDiv) {
        let debounceTimer;
        
        reviewTextArea.addEventListener('input', () => {
            clearTimeout(debounceTimer);
            const text = reviewTextArea.value.strip ? reviewTextArea.value.strip() : reviewTextArea.value.trim();
            
            if (text.length < 10) {
                checkStatusDiv.innerHTML = '';
                checkStatusDiv.className = '';
                return;
            }
            
            checkStatusDiv.innerHTML = '<span class="checking-loader">Analyzing content patterns...</span>';
            checkStatusDiv.style.color = 'var(--text-secondary)';
            
            debounceTimer = setTimeout(() => {
                fetch('/check-review-text', {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json'
                    },
                    body: JSON.stringify({ text: text })
                })
                .then(response => response.json())
                .then(data => {
                    if (data.status === 'warning') {
                        checkStatusDiv.className = 'checker-warning-alert';
                        checkStatusDiv.innerHTML = `
                            ⚠️ <strong>Pattern Warning:</strong> ${data.message} 
                            (Confidence: ${(data.confidence * 100).toFixed(0)}%)
                            <br><small style="opacity:0.8">Highly repetitive phrasing or promotional jargon detected. Posting this review will trigger admin moderation filters.</small>
                        `;
                        checkStatusDiv.style.color = 'var(--accent-red)';
                        checkStatusDiv.style.marginTop = '0.5rem';
                        checkStatusDiv.style.fontSize = '0.9rem';
                        checkStatusDiv.style.background = 'rgba(239, 68, 68, 0.05)';
                        checkStatusDiv.style.padding = '0.75rem';
                        checkStatusDiv.style.borderRadius = '8px';
                        checkStatusDiv.style.border = '1px solid rgba(239, 68, 68, 0.2)';
                    } else if (data.status === 'safe') {
                        checkStatusDiv.className = 'checker-safe-alert';
                        checkStatusDiv.innerHTML = `✓ <strong>Looks natural!</strong> This review appears genuine.`;
                        checkStatusDiv.style.color = 'var(--accent-green)';
                        checkStatusDiv.style.marginTop = '0.5rem';
                        checkStatusDiv.style.fontSize = '0.9rem';
                        checkStatusDiv.style.background = 'rgba(16, 185, 129, 0.05)';
                        checkStatusDiv.style.padding = '0.75rem';
                        checkStatusDiv.style.borderRadius = '8px';
                        checkStatusDiv.style.border = '1px solid rgba(16, 185, 129, 0.2)';
                    } else {
                        checkStatusDiv.innerHTML = '';
                    }
                })
                .catch(err => {
                    console.error("Failed to run live review checks:", err);
                    checkStatusDiv.innerHTML = '';
                });
            }, 500); // 500ms debounce
        });
    }
});
