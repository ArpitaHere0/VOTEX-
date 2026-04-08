/**
 * VOTEX - Face Recognition E-Voting System
 * Frontend JavaScript
 */

document.addEventListener('DOMContentLoaded', () => {
    // Initialize tooltips and popovers if any
    const tooltipTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="tooltip"]'));
    tooltipTriggerList.map(function (tooltipTriggerEl) {
        return new bootstrap.Tooltip(tooltipTriggerEl);
    });

    // Handle Webcam Initialization (Mocked for frontend demonstration)
    const video = document.getElementById('webcam-feed');
    if (video) {
        initWebcam(video);
    }

    // Form Submissions
    const registerForm = document.getElementById('registerForm');
    if (registerForm) {
        registerForm.addEventListener('submit', handleRegistration);
    }

    // Capture Face Button
    const captureBtn = document.getElementById('captureFaceBtn');
    if (captureBtn) {
        captureBtn.addEventListener('click', captureFace);
    }

    // Scan Face Button
    const scanFaceBtn = document.getElementById('scanFaceBtn');
    if (scanFaceBtn) {
        scanFaceBtn.addEventListener('click', scanFace);
    }

    // Confirm Vote Button in Modal
    const confirmVoteBtn = document.getElementById('confirmVoteBtn');
    if (confirmVoteBtn) {
        confirmVoteBtn.addEventListener('click', submitVote);
    }
});

/**
 * Request access to the user's webcam and stream it to the video element.
 */
async function initWebcam(videoElement) {
    try {
        const stream = await navigator.mediaDevices.getUserMedia({ 
            video: { facingMode: 'user', width: 640, height: 480 } 
        });
        videoElement.srcObject = stream;
        videoElement.play();
    } catch (err) {
        console.error("Error accessing webcam:", err);
        showToast('Camera Error', 'Unable to access webcam. Please check permissions.', 'danger');
        
        // Show fallback UI for demonstration purposes if camera fails
        const container = document.querySelector('.webcam-container');
        if (container) {
            container.innerHTML = '<div class="text-white text-center p-4"><i class="bi bi-camera-video-off fs-1"></i><p class="mt-2">Camera Unavailable<br><small>Check permissions or use local environment.</small></p></div>';
        }
    }
}

// Global variable to store the captured face before form submission
let globalCapturedFaceImage = null;

/**
 * Handle voter registration form submission
 */
async function handleRegistration(e) {
    e.preventDefault();
    const btn = document.getElementById('submitRegisterBtn');
    const originalText = btn.innerHTML;
    
    // Get form data
    const fullName = document.getElementById('fullName').value;
    const voterId = document.getElementById('voterId').value;
    const age = document.getElementById('age').value;
    const gender = document.getElementById('gender').value;

    if (!globalCapturedFaceImage) {
        showToast('Error', 'Please capture your face first!', 'danger');
        return;
    }


    btn.innerHTML = '<span class="spinner-border spinner-border-sm" role="status" aria-hidden="true"></span> Registering...';
    btn.disabled = true;

    try {
        const response = await fetch('/api/register', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                voter_id: voterId,
                face_image_base64: globalCapturedFaceImage,
                face_embedding: null,
                // Passing extra frontend data just in case, though backend currently only needs the 3
                full_name: fullName,
                age: age,
                gender: gender
            })
        });

        const data = await response.json();

        if (response.ok && data.status === 'success') {
            showToast('Registration Successful', 'Voter profile securely created and verified.', 'success');
            e.target.reset();
            globalCapturedFaceImage = null; // Clear it for next registration
            updateStatus('statusBox', 'Ready to capture', 'status-neutral');
            
            setTimeout(() => { window.location.href = 'authenticate.html'; }, 2000);
        } else {
            showToast('Registration Error', data.error || 'Failed to register voter.', 'danger');
        }
    } catch (error) {
        console.error('API Error:', error);
        showToast('Connection Error', 'Failed to connect to the server.', 'danger');
    } finally {
        btn.innerHTML = originalText;
        btn.disabled = false;
    }
}

/**
 * Simulate face capture process during registration
 */
function captureFace() {
    const statusBox = document.getElementById('statusBox');
    const container = document.querySelector('.webcam-container');
    
    // Actually capture the canvas base64 image NOW while they are holding up the photo
    const video = document.getElementById('webcam-feed');
    if (video && video.videoWidth > 0 && video.srcObject) {
        const canvas = document.createElement('canvas');
        canvas.width = video.videoWidth;
        canvas.height = video.videoHeight;
        canvas.getContext('2d').drawImage(video, 0, 0, canvas.width, canvas.height);
        globalCapturedFaceImage = canvas.toDataURL('image/jpeg');
    } else {
        showToast('Camera Error', 'Camera not active. Mock data will be used if allowed.', 'danger');
        return;
    }
    
    // Add visual scan effect
    container.classList.add('scanning');
    updateStatus('statusBox', '<i class="bi bi-arrow-repeat spin"></i> Capturing face features...', 'status-processing');

    setTimeout(async () => {
        container.classList.remove('scanning');
        updateStatus('statusBox', '<i class="bi bi-check-circle-fill"></i> Biometrics captured successfully!', 'status-success');
        showToast('Face Captured', 'You can now submit the form.', 'success');
        
        // Enable register button if form is valid
        const submitBtn = document.getElementById('submitRegisterBtn');
        if(submitBtn) submitBtn.disabled = false;
    }, 1500);
}

/**
 * Simulate face scanning process during authentication
 */
async function scanFace() {
    const statusBox = document.getElementById('authStatusBox');
    const container = document.querySelector('.webcam-container');
    const btn = document.getElementById('scanFaceBtn');
    
    if(!container || !statusBox) return;

    btn.disabled = true;
    container.classList.add('scanning');
    updateStatus('authStatusBox', '<i class="bi bi-hourglass-split"></i> Scanning biometric data...', 'status-processing');

    // Simulate backend processing time
    setTimeout(async () => {
        updateStatus('authStatusBox', '<i class="bi bi-search"></i> Verifying identity...', 'status-processing');
        
        try {
            // 1. Capture real face image from the webcam
            let faceImageBase64 = null;
            const video = document.getElementById('webcam-feed');
            if (video && video.videoWidth > 0 && video.srcObject) {
                const canvas = document.createElement('canvas');
                canvas.width = video.videoWidth;
                canvas.height = video.videoHeight;
                canvas.getContext('2d').drawImage(video, 0, 0, canvas.width, canvas.height);
                faceImageBase64 = canvas.toDataURL('image/jpeg');
            }

            // Simulated embedding capture fallback for testing
            const mockFaceEmbedding = faceImageBase64 ? null : Array.from({length: 128}, (_, i) => i * 0.01);
            
            const response = await fetch('/api/face-auth', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({
                    captured_face_image: faceImageBase64,
                    captured_face_embedding: mockFaceEmbedding
                })
            });

            const data = await response.json();
            container.classList.remove('scanning');

            if (response.ok && data.status === 'success') {
                updateStatus('authStatusBox', '<i class="bi bi-shield-check"></i> Face matched! Redirecting to vote...', 'status-success');
                
                // Store voter_id in sessionStorage for the next page
                sessionStorage.setItem('current_voter_id', data.voter_id);
                
                setTimeout(() => { window.location.href = 'vote.html'; }, 1500);
            } else {
                updateStatus('authStatusBox', '<i class="bi bi-shield-x"></i> Face Not Recognized. Please try again.', 'status-error');
                showToast('Authentication Failed', 'Secure verification failed. Ensure good lighting.', 'danger');
                btn.disabled = false;
            }
        } catch (error) {
            console.error("Auth API Error:", error);
            container.classList.remove('scanning');
            updateStatus('authStatusBox', '<i class="bi bi-exclamation-triangle"></i> System Error. Please try again.', 'status-error');
            btn.disabled = false;
        }
    }, 1500);
}

// Global selected party var
let selectedPartyId = null;
let selectedCandidateName = null;
let selectedPartyName = null;

/**
 * Set up vote modal data
 */
function setCandidateVote(candidateName, partyName, partyId) {
    const candidateSpan = document.getElementById('modalCandidateName');
    const partySpan = document.getElementById('modalPartyName');
    
    if (candidateSpan) candidateSpan.textContent = candidateName;
    if (partySpan) partySpan.textContent = partyName;
    
    selectedPartyId = partyId;
    selectedCandidateName = candidateName;
    selectedPartyName = partyName;
}

/**
 * Submit vote logic inside modal
 */
async function submitVote() {
    const btn = document.getElementById('confirmVoteBtn');
    const originalText = btn.innerHTML;
    
    const currentVoterId = sessionStorage.getItem('current_voter_id');
    
    if (!currentVoterId) {
        showToast('Session Error', 'Voter identity not found. Please authenticate again.', 'danger');
        setTimeout(() => { window.location.href = 'authenticate.html'; }, 2000);
        return;
    }
    
    if (!selectedPartyId) {
        showToast('Error', 'No candidate selected', 'danger');
        return;
    }

    btn.innerHTML = '<span class="spinner-border spinner-border-sm" role="status" aria-hidden="true"></span> Recording...';
    btn.disabled = true;

    try {
        const response = await fetch('/api/vote', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                voter_id: currentVoterId,
                party_id: parseInt(selectedPartyId)
            })
        });

        const data = await response.json();

        if (response.ok && data.status === 'success') {
            // Close modal
            const modal = bootstrap.Modal.getInstance(document.getElementById('confirmVoteModal'));
            if (modal) modal.hide();
            
            // Clear session to prevent going back
            sessionStorage.removeItem('current_voter_id');
            
            // Store voted candidate details for success page
            if (selectedCandidateName) sessionStorage.setItem('voted_candidate_name', selectedCandidateName);
            if (selectedPartyName) sessionStorage.setItem('voted_party_name', selectedPartyName);
            
            // Redirect to success
            window.location.href = 'success.html';
        } else {
            // Close modal to show error context
            const modal = bootstrap.Modal.getInstance(document.getElementById('confirmVoteModal'));
            if (modal) modal.hide();
            
            showToast('Voting Error', data.error || 'Failed to record vote.', 'danger');
            btn.innerHTML = originalText;
            btn.disabled = false;
        }
    } catch (error) {
        console.error("API Error:", error);
        showToast('Connection Error', 'Failed to connect to the server.', 'danger');
        btn.innerHTML = originalText;
        btn.disabled = false;
    }
}

/**
 * Helper to update status boxes
 */
function updateStatus(elementId, htmlContent, className) {
    const el = document.getElementById(elementId);
    if (el) {
        el.innerHTML = htmlContent;
        el.className = 'face-status ' + className;
    }
}

/**
 * Show a Bootstrap Toast Notification
 */
function showToast(title, message, type='primary') {
    // Create toast container if it doesn't exist
    let container = document.getElementById('toastWrapper');
    if (!container) {
        container = document.createElement('div');
        container.id = 'toastWrapper';
        container.className = 'toast-container position-fixed top-0 start-50 translate-middle-x p-3 mt-4';
        container.style.zIndex = '1055';
        document.body.appendChild(container);
    }

    const icon = type === 'success' ? 'check-circle-fill' : type === 'danger' ? 'exclamation-circle-fill' : 'info-circle-fill';
    
    const toastHtml = `
        <div class="toast align-items-center text-bg-${type} border-0" role="alert" aria-live="assertive" aria-atomic="true">
            <div class="d-flex">
                <div class="toast-body d-flex align-items-center gap-2">
                    <i class="bi bi-${icon} fs-5"></i>
                    <div>
                        <strong>${title}</strong><br>
                        <span class="small">${message}</span>
                    </div>
                </div>
                <button type="button" class="btn-close btn-close-white me-2 m-auto" data-bs-dismiss="toast" aria-label="Close"></button>
            </div>
        </div>
    `;

    const toastElement = document.createElement('div');
    toastElement.innerHTML = toastHtml;
    const toastNode = toastElement.firstElementChild;
    container.appendChild(toastNode);

    const bsToast = new bootstrap.Toast(toastNode, { autohide: true, delay: 5000 });
    bsToast.show();
    
    // Clean up DOM after hide
    toastNode.addEventListener('hidden.bs.toast', () => {
        toastNode.remove();
    });
}
