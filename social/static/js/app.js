function getCookie(name) {
    const value = `; ${document.cookie}`;
    const parts = value.split(`; ${name}=`);
    if (parts.length === 2) return parts.pop().split(';').shift();
    return null;
}

const csrftoken = getCookie('csrftoken');

document.addEventListener('click', async (e) => {
    const likeBtn = e.target.closest('.like-btn');
    if (likeBtn) {
        e.preventDefault();
        const postId = likeBtn.dataset.postId;
        likeBtn.disabled = true;
        try {
            const res = await fetch(`/post/${postId}/like/`, {
                method: 'POST',
                headers: { 'X-CSRFToken': csrftoken },
            });
            if (res.status === 401 || res.status === 403) {
                window.location.href = '/accounts/login/';
                return;
            }
            const data = await res.json();
            likeBtn.classList.toggle('liked', data.liked);
            likeBtn.querySelector('.like-count').textContent = data.like_count;
        } catch (err) {
            console.error('Like toggle failed', err);
        } finally {
            likeBtn.disabled = false;
        }
        return;
    }

    const followBtn = e.target.closest('.follow-btn');
    if (followBtn) {
        e.preventDefault();
        const username = followBtn.dataset.username;
        followBtn.disabled = true;
        try {
            const res = await fetch(`/u/${username}/follow/`, {
                method: 'POST',
                headers: { 'X-CSRFToken': csrftoken },
            });
            if (res.status === 401 || res.status === 403) {
                window.location.href = '/accounts/login/';
                return;
            }
            const data = await res.json();
            if (data.error) {
                alert(data.error);
                return;
            }
            followBtn.textContent = data.following ? 'Following' : 'Follow';
            followBtn.classList.toggle('btn-primary', !data.following);
            followBtn.classList.toggle('btn-outline', data.following);

            const followerCountEl = document.querySelector('.profile-stats span:nth-child(2) strong');
            if (followerCountEl) followerCountEl.textContent = data.follower_count;
        } catch (err) {
            console.error('Follow toggle failed', err);
        } finally {
            followBtn.disabled = false;
        }
    }
});
