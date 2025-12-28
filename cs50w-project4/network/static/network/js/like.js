function sendLike(postId) {
    fetch("/post_like/", {
        method: "POST",
        headers: {
            "Content-Type": "application/json",
            "X-CSRFToken": getCookie("csrftoken")
        },
        body: JSON.stringify({ post_id: postId })
    })
    .then(response => {
        if (!response.ok) throw new Error('Error en la red');
        return response.json();
    })
    .then(data => {
        if (data.success) {
            const likesCountElement = document.getElementById(`likes-count-${postId}`);
            const heartIcon = document.getElementById(`heart-icon-${postId}`);

            // Actualizar contador
            if (likesCountElement) {
                likesCountElement.textContent = data.likes_count;
            }

            // Actualizar ícono
            if (heartIcon) {
                heartIcon.className = `bi ${data.is_liked ? 'bi-heart-fill text-danger' : 'bi-heart text-secondary'}`;
            }
        }
    })
    .catch(error => console.error("Error:", error));
}