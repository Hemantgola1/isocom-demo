from flask import Flask, session, render_template, redirect, url_for, request
from flask_bcrypt import Bcrypt
from flask_sqlalchemy import SQLAlchemy
from werkzeug.utils import secure_filename
import os
import time
from flask import jsonify
# from flask_sqlalchemy import func
from datetime import datetime
from flask_socketio import SocketIO, join_room, leave_room, emit
from sqlalchemy import and_, or_

app = Flask(__name__)
bcrypt = Bcrypt(app=app)
app.secret_key = 'isocom'
app.config['UPLOAD_FOLDER'] = 'static/profile_photos'
app.config['P_UPLOAD_FOLDER'] = 'static/post_images'
app.config['SQLALCHEMY_DATABASE_URI'] = 'mysql+pymysql://root:@localhost/isocom'
# app.secret_key = "sessionKey"
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app=app)

socketio = SocketIO(app, cors_allowed_origins="*")

class User(db.Model):
    __tablename__ = "user"
    s_no = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String, nullable=False)
    password = db.Column(db.String, nullable=False)
    username = db.Column(db.String, nullable=False)
    gender = db.Column(db.String, nullable=False)
    dob = db.Column(db.String, nullable=False)
    profile_url = db.Column(db.String, nullable=False)

class Bios(db.Model):
    __tablename__ = "bios"
    s_no = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String, nullable=False)
    email = db.Column(db.String, nullable=False)
    bio = db.Column(db.String, nullable=False)

class Contact(db.Model):
    __tablename__ = "contact"
    s_no = db.Column(db.Integer, primary_key=True)
    main_user = db.Column(db.String, nullable=False)
    the_email = db.Column(db.String, nullable=False)
    name_saved = db.Column(db.String, nullable=False)
    the_username = db.Column(db.String, nullable=False)

class Post(db.Model):
    __tablename__ = "post"
    s_no = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String, nullable=False)
    image = db.Column(db.String, nullable=False)
    caption = db.Column(db.String, nullable=False)
    # the_username = db.Column(db.String, nullable=False)

class Message(db.Model):
    __tablename__ = "message"
    s_no = db.Column(db.Integer, primary_key=True)
    sender = db.Column(db.String, nullable=False)        # sender email
    receiver = db.Column(db.String, nullable=False)      # receiver email
    content = db.Column(db.String, nullable=False)
    timestamp = db.Column(db.DateTime, default=datetime.now)
    is_read = db.Column(db.Boolean, default=False)


class Follow(db.Model):
    __tablename__ = "follow"
    s_no = db.Column(db.Integer, primary_key=True)
    followed_by = db.Column(db.String, nullable=False)
    followed_to = db.Column(db.String, nullable=False)
    # bio = db.Column(db.String, nullable=False)

@app.route('/', methods=['POST', 'GET'])
def login():
    message = ""
    if 'user' in session:
        return redirect(url_for('home'))
    elif request.method == 'POST':
        email = request.form['email']
        password = request.form['password']
        user = User.query.filter_by(email=email).first()
        if user and password == user.password:
            session["user"] = email
            return redirect(url_for('home'))
        else:
            message = "Invalid Credentials"
            session['message'] = message
            return render_template('login.html', message=message)
    else:
        # mainmessage = session.get('message')
        # session.pop('message')
        return render_template('login.html')

@app.route('/signup', methods=['POST', 'GET'])
def signup():
    user = session.get('user')
    message = ""
    if user:
        return redirect(url_for('home'))
    elif request.method == 'POST':
        email = request.form['email']
        password = request.form['password']
        cpassword = request.form['cpassword']
        username = request.form['username']
        gender = request.form['gender']
        dob = request.form['dob']
        profile_photo = request.files['profile_photo']
        doesUserExists = User.query.filter_by(email=email).first()
        doesusernameExists = User.query.filter_by(username=username).first()
        if doesusernameExists:
            message = "Username already exists"
            return render_template('signup.html', message=message)
        if doesUserExists:
            message = "Email already exists"
            return render_template('signup.html', message=message)
        else:
            if password != cpassword:
                message = "Passwords do not Match"
                return render_template('signup.html', message=message)
            else:
                if profile_photo:
                    og_filename = secure_filename(profile_photo.filename)
                    timestamp = int(time.time())
                    filename = f"{timestamp}_{og_filename}"
                    photo_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
                    profile_photo.save(photo_path)
                    profile_url = f"/static/profile_photos/{filename}"

                    hashed_password = bcrypt.generate_password_hash(password).decode('utf-8')

                    new_user = User(
                        email=email,
                        password=hashed_password,
                        username=username,
                        gender=gender,
                        dob=dob,
                        profile_url=profile_url
                    )

                    db.session.add(new_user)
                    db.session.commit()
                    session['user'] = email
                    return redirect(url_for('home'))
                else:
                    profile_url = f"/static/profile_photos/default.jpg"

                    # hashed_password = bcrypt.generate_password_hash(password).decode('utf-8')
                    hashed_password = password

                    new_user = User(
                        email=email,
                        password=hashed_password,
                        username=username,
                        gender=gender,
                        dob=dob,
                        profile_url=profile_url
                    )

                    db.session.add(new_user)
                    db.session.commit()
                    session['user'] = email
                    return redirect(url_for('home'))
    else:
        return render_template('signup.html')

@app.route('/home')
def home():
    if 'user' in session:
        # session.pop('user', None)
        useremail = session.get("user")
        user = User.query.filter_by(email=useremail).first()
        return render_template('index.html', user=user)
    else:
        return redirect(url_for('login'))

@app.route('/search_user')
def search_user():
    if 'user' not in session:
        return jsonify([])  # agar login nahi hai toh kuch na bhejo

    query = request.args.get('q', '').strip().lower()
    current_email = session.get('user')  # current logged in user ka email
    results = []

    if query:
        users = User.query.filter(User.username.like(f"%{query}%")).all()
        for u in users:
            if u.email != current_email:  # apni profile skip karo
                results.append({
                    'username': u.username,
                    'profile_url': u.profile_url
                })

    return jsonify(results)

@app.route('/@<username>/home')
def profile_home(username):
    is_following = ""
    doesuserExist = User.query.filter_by(username=username).first()
    if doesuserExist:
        mainUser = session.get('user')
        isMainUserFollows = Follow.query.filter_by(followed_to=doesuserExist.email, followed_by=mainUser).first()
        if isMainUserFollows:
            followbtnC = "Following"  # already following
        else:
            followbtnC = "Follow"  # not following
        getBio = Bios.query.filter_by(username=doesuserExist.username, email=doesuserExist.email).first()
        getFollowers = Follow.query.filter_by(followed_to=doesuserExist.email).all()
        followersCount = len(getFollowers)
        getFollowing = Follow.query.filter_by(followed_by=doesuserExist.email).all()
        followingCount = len(getFollowing)
        posts_o_user = Post.query.filter_by(email=doesuserExist.email).all()
        total_posts = len(posts_o_user)
        if getBio:
            # followbtnC = ""
            mainUser = session.get('user')
            # mainUser = session.get('user')
            isMainUserFollows = Follow.query.filter_by(followed_to=doesuserExist.email, followed_by=mainUser).first()
            is_following = bool(isMainUserFollows)

            return render_template('profile.html',
                           user=doesuserExist,
                           bio=getBio.bio,
                           followers=followersCount,
                           following=followingCount,
                        #    mainMail=mainUser,
                           is_following=is_following,
                           m_f=followbtnC,
                           total_posts=total_posts)
        else:
            return render_template('profile.html',
                           user=doesuserExist,
                           bio="Nothing Is In Bio",
                           followers=followersCount,
                           following=followingCount,
                        #    mainMail=mainUser,
                           is_following=is_following,
                           m_f=followbtnC,
                           total_posts=total_posts)
        # return render_template('profile.html', user=doesuserExist)
    else:
        return redirect(url_for('home'))

# @app.route('/@<username>')
# def gtf(username):
#     return redirect(url_for(f'profile_home({username})'))

@app.route('/follow', methods=['POST'])
def follow_user():
    print("Follow route hit!")
    if 'user' not in session:
        return jsonify({"status": "error", "message": "Not logged in"}), 401

    data = request.get_json()
    followed_to = data.get('followed_to')
    followed_by = session.get('user')

    if followed_by == followed_to:
        return jsonify({"status": "error", "message": "Cannot follow yourself"}), 400

    existing = Follow.query.filter_by(followed_by=followed_by, followed_to=followed_to).first()

    if existing:
        db.session.delete(existing)
        db.session.commit()
        return jsonify({"status": "unfollowed"})
    else:
        new_follow = Follow(followed_by=followed_by, followed_to=followed_to)
        db.session.add(new_follow)
        db.session.commit()
        return jsonify({"status": "followed"})

@app.route('/chat', methods=['POST', 'GET'])
def chat():
    user = session.get('user')
    if not user:
        print("❌ User not in session — redirecting to /home")
        return redirect(url_for('home'))

    # ✅ Add contact logic
    if request.method == 'POST':
        email_of_user = request.form['ename']
        username_of_user = request.form['thename']
        the_main_name = session.get('user')

        print(f"🟢 Adding contact — Email: {email_of_user}, Name: {username_of_user}")

        c_user = User.query.filter_by(email=email_of_user).first()
        if c_user:
            already_exists = Contact.query.filter_by(
                main_user=the_main_name,
                the_email=email_of_user
            ).first()

            if already_exists:
                print("⚠️ Contact already exists, skipping insert.")
            else:
                print("✅ Contact added successfully!")
                new_contact = Contact(
                    main_user=the_main_name,
                    the_email=email_of_user,
                    name_saved=username_of_user,
                    the_username=c_user.username
                )
                db.session.add(new_contact)
                db.session.commit()
        else:
            print("❌ No user found with that email!")

        return redirect(url_for('chat'))

    # ✅ Fetch contacts only for current user
    print(f"🟢 Logged in as: {user}")
    contacts = Contact.query.filter_by(main_user=user).all()
    print(f"📋 Found {len(contacts)} contacts for this user")

    chat_users = []
    for contact in contacts:
        # print(f"➡️ Contact email: {contact.the_email}, saved name: {contact.name_saved}")
        chat_user = User.query.filter_by(email=contact.the_email).first()
        if chat_user:
            # print(f"✅ Matched user found: {chat_user.username}, profile: {chat_user.profile_url}")
            chat_users.append({
                "chat_user": contact.name_saved,
                "mainuser": chat_user.profile_url,
                "the_username": contact.the_email
            })
        else:
            print(f"❌ No matching user found for contact: {contact.the_email}")


    return render_template('chat.html', the_chat=chat_users)

@app.route('/studio')
def studioCreate():
    user = session.get("user")
    if user:
        return render_template('studio.html')
    else:
        return redirect(url_for('home'))

@app.route('/studio/customize')
def customize():
    user = session.get("user")
    if user:
        return render_template('customize.html')
    else:
        return redirect(url_for('home'))

@app.route('/studio/post', methods=['POST', 'GET'])
def addpost():
    user = session.get('user')
    if user:
        your_posts = Post.query.filter_by(email=user).all()
        if request.method == 'POST':
            postimage = request.files['postfile']
            caption = request.form['caption']
            if postimage:
                og_filename = secure_filename(postimage.filename)
                timestamp = int(time.time())
                filename = f"{timestamp}_{og_filename}"
                photo_path = os.path.join(app.config['P_UPLOAD_FOLDER'], filename)
                postimage.save(photo_path)
                postimage_url = f"/static/post_images/{filename}"

                new_post = Post(
                    email=user,
                    image=postimage_url,
                    caption=caption
                )
                
                db.session.add(new_post)
                db.session.commit()
                return redirect(url_for('addpost'))
            else:
                new_post = Post(
                    email=user,
                    image="no_photo",
                    caption=caption
                )
                
                db.session.add(new_post)
                db.session.commit()

                return redirect(url_for('addpost'))
        return render_template('addpost.html', my_posts=your_posts)
    else:
        return redirect(url_for('home'))

@app.route('/posts')
def posts():
    mainpost = []
    if 'user' in session:
        # session.pop('user', None)
        useremail = session.get("user")
        user = User.query.filter_by(email=useremail).first()
        postsd = Post.query.all()
        for post in postsd:
            up_of_po = User.query.filter_by(email=post.email).first()
            mainpost.append({
                "thepost": post,
                "up": up_of_po
            })
        return render_template('posts.html', user=user, mainpost=mainpost)
    else:
        return redirect(url_for('login'))

@app.route('/logout')
def logout():
    session.pop("user")
    return redirect(url_for('home'))

@app.route('/profile')
def your_profile():
    if "user" in session:
        you = session.get("user")
        user = User.query.filter_by(email=you).first()
        bio = Bios.query.filter_by(email=you).first()
        total_posts = len(Post.query.filter_by(email=you).all())
        followers = len(Follow.query.filter_by(followed_to=you).all())
        following = len(Follow.query.filter_by(followed_by=you).all())
        
        return render_template('your_profile.html', user=user, bio=bio, followers=followers, following=following, total_posts=total_posts)
    else:
        return redirect(url_for('home'))

@app.route('/messages/<other_email>')
def get_messages(other_email):
    if 'user' not in session:
        return jsonify([])

    current = session.get('user')
    other = other_email
    msgs = Message.query.filter(
        or_(
            and_(Message.sender == current, Message.receiver == other),
            and_(Message.sender == other, Message.receiver == current)
        )
    ).order_by(Message.timestamp.asc()).all()

    result = []
    for m in msgs:
        result.append({
            'id': m.s_no,
            'sender': m.sender,
            'receiver': m.receiver,
            'content': m.content,
            'timestamp': m.timestamp.isoformat()
        })
    return jsonify(result)

@app.errorhandler(404)
def page_not_found(e):
    return redirect(url_for('home'))

@socketio.on('join')
def handle_join(data):
    # data: { 'room': room_name, 'user': user_email }
    room = data.get('room')
    join_room(room)
    # optional: notify
    emit('status', {'msg': f"{data.get('user')} joined the room."}, room=room)

@socketio.on('leave')
def handle_leave(data):
    room = data.get('room')
    leave_room(room)
    emit('status', {'msg': f"{data.get('user')} left the room."}, room=room)

@socketio.on('send_message')
def handle_send_message(data):
    """
    data: {
      'room': room_name,
      'sender': sender_email,
      'receiver': receiver_email,
      'content': 'text message'
    }
    """
    room = data.get('room')
    sender = data.get('sender')
    receiver = data.get('receiver')
    content = data.get('content', '').strip()

    if not content:
        return

    # Save message to DB
    m = Message(sender=sender, receiver=receiver, content=content)
    db.session.add(m)
    db.session.commit()

    payload = {
        'id': m.s_no,
        'sender': m.sender,
        'receiver': m.receiver,
        'content': m.content,
        'timestamp': m.timestamp.isoformat()
    }

    # Emit to room so both sender and receiver receive it in realtime
    emit('receive_message', payload, room=room)


if __name__ == "__main__":
    socketio.run(app, debug=True, port=3000, host='0.0.0.0')