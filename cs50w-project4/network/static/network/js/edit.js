document.addEventListener("DOMContentLoaded", function () {});

editPost = (post_id) => {
    let content = document.getElementById("content-" + post_id);
    let text = content.innerText;
    let textarea = document.createElement("textarea");
    let button = document.createElement("button");

    textarea.id = "edit-" + post_id;
    textarea.value = text;
    button.innerText = "Save";

    button.onclick = () => {
        fetch('/edit-post/', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                'X-CSRFToken': getCookie('csrftoken')
            },
            body: JSON.stringify({
                post_id: post_id,
                content: textarea.value
            })
        })
        .then(response => response.json())
        .then(data => {
            if (data.success) {
                let newContent = document.createElement("div");
                newContent.id = "content-" + post_id;
                newContent.innerText = textarea.value;
                textarea.parentNode.replaceChild(newContent, textarea);
                button.remove();
            } else {
                alert("Error al guardar el post");
            }
        });
    };

    content.parentNode.replaceChild(textarea, content);
    textarea.parentNode.appendChild(button);
};

