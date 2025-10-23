const menuBtn = document.getElementById('menu');
const left = document.querySelector('.left');
const input = document.getElementById('searchinp');
const button = document.getElementById('searchbtn');
const addBtn = document.getElementById('add');
const addLink = document.getElementById('add-links');
const addCona = document.getElementById('add-c');
const p_photo = document.getElementById('profile');
const createp = document.getElementById('createp');
const post_c = document.getElementById('post_c');
const probtnop = document.getElementById('probtnop');
const comadder = document.getElementById('comm');
const idsearch = document.getElementById('idsearch');

menuBtn.addEventListener('click', () => {
    left.classList.toggle('expanded');
});

button.addEventListener('click', () => {
    input.classList.toggle('on');
});

document.addEventListener("DOMContentLoaded", () => {
    const searchInput = document.getElementById("searchid");
    const resultsBox = document.getElementById("searchResults");

    if (searchInput) {
        searchInput.addEventListener("input", async () => {
            const query = searchInput.value.trim().toLowerCase();

            if (query.length === 0) {
                resultsBox.innerHTML = "";
                return;
            }

            try {
                const res = await fetch(`/search_user?q=${encodeURIComponent(query)}`);
                const data = await res.json();

                if (data.length === 0) {
                    resultsBox.innerHTML = "<p>No users found</p>";
                    return;
                }

                resultsBox.innerHTML = data.map(user => `
                    <div class="result-item">
                        <img src="${user.profile_url}" alt="profile" class="result-img">
                        <span><a href="/@${user.username}/home">${user.username}</a></span>
                    </div>
                `).join("");

            } catch (err) {
                console.error("Error fetching users:", err);
            }
        });
    }
});

// Follow/Unfollow function (global)
async function followUser(btn) {
    const followedTo = btn.getAttribute("data-email");
    const followersElem = document.querySelector(".po-fo h3:nth-child(2)");

    try {
        const response = await fetch("/follow", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ followed_to: followedTo })
        });

        const data = await response.json();

        if (data.status === "followed") {
            btn.classList.add("following");
            btn.textContent = "Following";
            btn.style.backgroundColor = "#444"

            if (followersElem) {
                let count = parseInt(followersElem.textContent.split(" ")[0]);
                followersElem.textContent = `${count + 1} Followers`;
            }
        } else if (data.status === "unfollowed") {
            btn.classList.remove("following");
            btn.textContent = "Follow";
            btn.style.backgroundColor = "#007bff"

            if (followersElem) {
                let count = parseInt(followersElem.textContent.split(" ")[0]);
                followersElem.textContent = `${count - 1} Followers`;
            }
        }
    } catch (err) {
        console.error(err);
    }
}

function openAdd()
{
    if (addLink.style.display == "none")
    {
        addLink.style.display = "block";
    }
    else
    {
        addLink.style.display = "none";
    }
}
async function addCon()
{
    if (addCona.style.display == "none")
    {
        addCona.style.display = "block";
    }
    else
    {
        addCona.style.display = "none";
    }
}



function createpost() {
    if (post_c.style.display == "none")
    {
        post_c.style.display = "block";
    }
    else
    {
        post_c.style.display = "none";
    }
}
function prob(){
    if (probtnop.style.display == "none")
    {
        probtnop.style.display = "block";
    }
    else
    {
        probtnop.style.display = "none";
    }
}

function acbar()
{
    if (comadder.style.display == "none")
    {
        comadder.style.display = "block";
        idsearch.style.display = "none";
    }
    else
    {
        comadder.style.display = "none";
        idsearch.style.display = "block";
    }
}
function closeChat()
{
    document.getElementById("rmess").style.display = "none";
    document.getElementById("lmess").style.display = "block";
}