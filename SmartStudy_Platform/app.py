from flask import Flask, render_template, redirect, url_for, request, session, flash, jsonify
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime, timedelta
import random
import requests
import os
from flask_migrate import Migrate
from flask_socketio import SocketIO, emit, join_room, leave_room
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)
# Load sensitive config from environment when available
app.config['SECRET_KEY'] = os.environ.get('SMARTSTUDY_SECRET') or 'smartstudy_ultra_secure_2026'
app.config['SQLALCHEMY_DATABASE_URI'] = os.environ.get('DATABASE_URL') or 'sqlite:///smartstudy.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db = SQLAlchemy(app)

# Database migrations
migrate = Migrate(app, db)

# Real-time socket server (used for chat/rooms)
socketio = SocketIO(app, cors_allowed_origins='*')

# --- DATABASE MODELS ---

class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_number = db.Column(db.String(20), unique=True)
    first_name = db.Column(db.String(50))
    last_name = db.Column(db.String(50))
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    sex = db.Column(db.String(20))
    age = db.Column(db.Integer)
    password = db.Column(db.String(120), nullable=False)
    xp = db.Column(db.Integer, default=0)
    bio = db.Column(db.Text)
    weak_subject = db.Column(db.String(100), default='Science')
    city = db.Column(db.String(100))
    country = db.Column(db.String(100), default="Nepal")
    grade = db.Column(db.String(50))
    avatar = db.Column(db.String(10), default='👨‍🎓')
    last_active = db.Column(db.DateTime, default=datetime.utcnow)


class FriendRequest(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    from_user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    to_user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    status = db.Column(db.String(20), default='pending')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    from_user = db.relationship('User', foreign_keys=[from_user_id])
    to_user = db.relationship('User', foreign_keys=[to_user_id])


class Notification(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    title = db.Column(db.String(200), nullable=False)
    message = db.Column(db.Text)
    notif_type = db.Column(db.String(50))
    read = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    user = db.relationship('User')


class StudySchedule(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    day = db.Column(db.String(20))  # Monday, Tuesday, etc
    start_time = db.Column(db.String(5))  # HH:MM format
    end_time = db.Column(db.String(5))  # HH:MM format
    subject = db.Column(db.String(100))  # Subject to study
    focus_mode = db.Column(db.Boolean, default=False)  # Enable distraction blocking
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    user = db.relationship('User')


class UserPreferences(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False, unique=True)
    notifications_enabled = db.Column(db.Boolean, default=True)
    hourly_news = db.Column(db.Boolean, default=True)  # Hourly news posts
    achievement_alerts = db.Column(db.Boolean, default=True)
    friend_requests = db.Column(db.Boolean, default=True)
    study_reminders = db.Column(db.Boolean, default=True)
    focus_mode_enabled = db.Column(db.Boolean, default=False)  # Block distractions
    dark_mode = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    user = db.relationship('User')


class Achievement(db.Model):
    """Unlockable badges and achievements"""
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    badge_name = db.Column(db.String(100), nullable=False)
    badge_emoji = db.Column(db.String(10))
    description = db.Column(db.Text)
    earned_at = db.Column(db.DateTime, default=datetime.utcnow)
    user = db.relationship('User')


class DailyChallenge(db.Model):
    """Daily challenges for bonus XP"""
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    challenge_type = db.Column(db.String(50))  # quiz, study, game
    challenge_name = db.Column(db.String(200))
    xp_reward = db.Column(db.Integer, default=50)
    completed = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    completed_at = db.Column(db.DateTime)
    user = db.relationship('User')


class StudyStreak(db.Model):
    """Track consecutive study days"""
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False, unique=True)
    current_streak = db.Column(db.Integer, default=0)
    longest_streak = db.Column(db.Integer, default=0)
    last_study_date = db.Column(db.DateTime)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    user = db.relationship('User')


class StudyAnalytics(db.Model):
    """Track user study statistics"""
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    study_date = db.Column(db.DateTime, default=datetime.utcnow)
    subject = db.Column(db.String(100))
    session_duration_minutes = db.Column(db.Integer)  # How long they studied
    xp_earned = db.Column(db.Integer, default=0)
    quiz_score = db.Column(db.Integer)  # 0-100
    user = db.relationship('User')


class StudyGroup(db.Model):
    """Collaborative study groups"""
    id = db.Column(db.Integer, primary_key=True)
    creator_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    group_name = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text)
    subject = db.Column(db.String(100))
    member_count = db.Column(db.Integer, default=1)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    creator = db.relationship('User')


# Inject `user` into all templates when available to avoid template errors
@app.context_processor
def inject_user():
    user = None
    try:
        if 'user_id' in session:
            user = User.query.get(session['user_id'])
    except Exception:
        user = None
    return {'user': user}

# --- ROUTES ---

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        existing_user = User.query.filter((User.username == request.form.get('username')) | (User.email == request.form.get('email'))).first()
        if existing_user:
            flash("Username or Email already exists!")
            return redirect(url_for('register'))

        hashed_pwd = generate_password_hash(request.form.get('password'), method='pbkdf2:sha256')
        
        new_user = User(
            first_name=request.form.get('first_name'),
            last_name=request.form.get('last_name'),
            username=request.form.get('username'),
            email=request.form.get('email'),
            sex=request.form.get('sex'),
            age=request.form.get('age'),
            password=hashed_pwd,
            user_number=f"STU-{random.randint(1000, 9999)}",
            city=request.form.get('city'),
            grade=request.form.get('grade'),
            weak_subject=request.form.get('weak_subject')
        )
        db.session.add(new_user)
        db.session.commit()
        flash("Registration successful! Please login.")
        return redirect(url_for('login'))
    
    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        login_input = request.form.get('username')
        user = User.query.filter((User.username == login_input) | (User.email == login_input)).first()
        
        if user and check_password_hash(user.password, request.form.get('password')):
            session['user_id'] = user.id
            user.last_active = datetime.utcnow()
            db.session.commit()
            return redirect(url_for('home'))
        
        flash("Invalid username/email or password")
    return render_template('login.html')

@app.route('/home')
def home():
    if 'user_id' not in session: return redirect(url_for('login'))
    user = User.query.get(session['user_id'])
    return render_template('home.html', user=user)


@app.route('/games')
def games_index():
    if 'user_id' not in session: return redirect(url_for('login'))
    return render_template('games.html')


@app.route('/games/puzzle')
def game_puzzle():
    if 'user_id' not in session: return redirect(url_for('login'))
    return render_template('puzzle.html')


@app.route('/games/word-guess')
def game_word_guess():
    if 'user_id' not in session: return redirect(url_for('login'))
    return render_template('word_guess.html')


@app.route('/chat')
def chat_page():
    if 'user_id' not in session: return redirect(url_for('login'))
    return render_template('chat.html')


@app.route('/group-video')
def group_video():
    if 'user_id' not in session: return redirect(url_for('login'))
    return render_template('group_video.html')

# --- API ROUTES (INFINITE FEED & SEARCH) ---

@app.route('/api/feed')
def get_feed():
    if 'user_id' not in session: return jsonify([])
    user = User.query.get(session['user_id'])
    
    mock_posts = [
        {
            "author": "SmartStudy AI",
            "time": "Just now",
            "title": f"Exclusive for {user.grade} Students",
            "content": f"New materials for {user.weak_subject} have been uploaded for the {user.city} region."
        },
        {
            "author": "Global Educator",
            "time": "3 hours ago",
            "title": "Exam Success Tip",
            "content": "Using Feynman technique on difficult topics can increase retention by 40%."
        }
    ]
    return jsonify(mock_posts)

@app.route('/api/search')
def search_logic():
    query = request.args.get('q', 'Topic')
    results = {
        "videos": [
            {"title": "Lesson 1", "url": "#", "thumb": "https://img.youtube.com/vi/dQw4w9WgXcQ/0.jpg"},
            {"title": "Lesson 2", "url": "#", "thumb": "https://img.youtube.com/vi/3JZ_D3ELwOQ/0.jpg"}
        ],
        "web": [
            {"title": "Full Notes", "url": "#"},
            {"title": "Practice Quiz", "url": "#"}
        ]
    }
    return jsonify(results)


@app.route('/api/hourly_news')
def hourly_news():
    """Returns rotating news feed (24 posts, one per hour)"""
    from datetime import datetime
    if 'user_id' not in session:
        return jsonify({'error': 'Not logged in'}), 401
    
    user = User.query.get(session['user_id'])
    current_hour = datetime.utcnow().hour  # 0-23
    
    # 24 different news posts rotating by hour
    news_feed = [
        {"hour": 0, "title": "🌙 Midnight Study Tip", "content": "Late night learners: Take a 5-min break every 25 mins to boost retention by 40%.", "type": "tip", "color": "#6366f1"},
        {"hour": 1, "title": "🧠 Brain Power Peak", "content": "Your brain is most receptive between 8-9 AM. Schedule hard topics then!", "type": "science", "color": "#a855f7"},
        {"hour": 2, "title": "📖 New Curriculum Alert", "content": f"Fresh {user.weak_subject} materials uploaded for Grade {user.grade}. Check Resources!", "type": "resource", "color": "#3b82f6"},
        {"hour": 3, "title": "🏆 Leaderboard Update", "content": "You climbed 5 places! Keep playing games to earn XP and rank up.", "type": "achievement", "color": "#f59e0b"},
        {"hour": 4, "title": "💪 Exam Prep Power", "content": "Mock tests boost exam scores by 25%. Try one today in Quiz section.", "type": "exam", "color": "#ef4444"},
        {"hour": 5, "title": "🌅 Morning Motivation", "content": "Consistency beats perfection. Aim for 30 mins daily, not 3 hours once a week.", "type": "motivation", "color": "#10b981"},
        {"hour": 6, "title": f"📚 {user.weak_subject} Mastery", "content": "You've earned 150 XP in " + user.weak_subject + "! You're in top 10% of your grade.", "type": "achievement", "color": "#f59e0b"},
        {"hour": 7, "title": "🎮 Game Challenge", "content": "Friends challenge: Play Word Guess with 3+ opponents and earn 50 bonus XP!", "type": "game", "color": "#a855f7"},
        {"hour": 8, "title": "🤝 Social Connect", "content": f"3 new friends from {user.city} joined. Visit Social tab to connect!", "type": "social", "color": "#06b6d4"},
        {"hour": 9, "title": "📝 Skill Test Time", "content": f"A live skill assessment for Grade {user.grade} {user.weak_subject} starts in 30 mins.", "type": "event", "color": "#8b5cf6"},
        {"hour": 10, "title": "🎯 Goal Tracking", "content": "You're 60% through your weekly goal. Push hard this week!", "type": "progress", "color": "#06b6d4"},
        {"hour": 11, "title": "🌍 Global Contest", "content": "Regional Science Quiz starts today. Top 100 win certificates!", "type": "competition", "color": "#f59e0b"},
        {"hour": 12, "title": "🍽️ Lunch Break Tip", "content": "Taking a meal break? Review notes for 10 mins after lunch to lock in memory.", "type": "tip", "color": "#6366f1"},
        {"hour": 13, "title": "📊 Progress Report", "content": "This month: +450 XP, 12 quizzes passed, 8 new friends. Great progress!", "type": "report", "color": "#10b981"},
        {"hour": 14, "title": "🎓 Advanced Topics", "content": f"Ready for advanced? New Grade {user.grade}+ materials now available!", "type": "resource", "color": "#3b82f6"},
        {"hour": 15, "title": "⏰ Focus Session", "content": "Study without distractions: Use Focus mode in Settings for distraction-free learning.", "type": "tip", "color": "#6366f1"},
        {"hour": 16, "title": "👥 Study Group Alert", "content": f"Your {user.city} study group is now online (5 members). Join group video?", "type": "social", "color": "#06b6d4"},
        {"hour": 17, "title": "🎬 Video Tutorial Drop", "content": f"New 3-part video series on {user.weak_subject} fundamentals dropped!", "type": "resource", "color": "#3b82f6"},
        {"hour": 18, "title": "🌆 Evening Review", "content": "Review today's learning. Spaced repetition increases memory retention by 50%.", "type": "tip", "color": "#6366f1"},
        {"hour": 19, "title": "🎪 Event Tonight", "content": f"Live streaming: Top educator solving {user.weak_subject} problems in 30 mins!", "type": "event", "color": "#8b5cf6"},
        {"hour": 20, "title": "🏅 Badge Unlock", "content": "Congratulations! You unlocked the 'Consistent Learner' badge! +25 XP.", "type": "achievement", "color": "#f59e0b"},
        {"hour": 21, "title": "🎵 Night Study Playlist", "content": "Listen to our curated Focus playlist on YouTube while studying.", "type": "resource", "color": "#3b82f6"},
        {"hour": 22, "title": "😴 Sleep Reminder", "content": "Proper sleep is crucial. Aim for 7-9 hours for optimal learning.", "type": "wellness", "color": "#10b981"},
        {"hour": 23, "title": "⭐ Daily Wrap-up", "content": "Great session today! Top performers get bonus XP tomorrow. See you then!", "type": "motivation", "color": "#10b981"}
    ]
    
    # Get news for current hour
    current_news = next((n for n in news_feed if n["hour"] == current_hour), news_feed[0])
    next_hour_index = (current_hour + 1) % 24
    next_news = next((n for n in news_feed if n["hour"] == next_hour_index), news_feed[1])
    
    return jsonify({
        "current": current_news,
        "next_update_in_minutes": 60 - datetime.utcnow().minute,
        "preview_next_hour": next_news
    })


# --- OTHER ROUTES ---

@app.route('/logout')
def logout():
    session.pop('user_id', None)
    return redirect(url_for('index'))

@app.route('/settings')
def settings():
    if 'user_id' not in session: return redirect(url_for('login'))
    user = User.query.get(session['user_id'])
    return render_template('settings.html', user=user)


@app.route('/dashboard')
def dashboard():
    if 'user_id' not in session: return redirect(url_for('login'))
    user = User.query.get(session['user_id'])
    return render_template('dashboard.html', user=user)


@app.route('/skills')
def skills():
    if 'user_id' not in session: return redirect(url_for('login'))
    user = User.query.get(session['user_id'])
    return render_template('skills.html', user=user)


@app.route('/quiz')
def quiz_page():
    if 'user_id' not in session: return redirect(url_for('login'))
    user = User.query.get(session['user_id'])
    return render_template('quiz.html', user=user)


@app.route('/notifications')
def notifications():
    if 'user_id' not in session: return redirect(url_for('login'))
    user = User.query.get(session['user_id'])
    notifs = Notification.query.filter_by(user_id=user.id).order_by(Notification.created_at.desc()).all()
    return render_template('notifications.html', user=user, notifications=notifs)


@app.route('/social')
def social():
    if 'user_id' not in session: return redirect(url_for('login'))
    user = User.query.get(session['user_id'])
    # Get friend requests
    requests = FriendRequest.query.filter_by(to_user_id=user.id, status='pending').all()
    # Get friends (accepted friend requests)
    friends = db.session.query(User).join(FriendRequest, 
        (FriendRequest.to_user_id == user.id) & (FriendRequest.from_user_id == User.id) & (FriendRequest.status == 'accepted')
    ).union(
        db.session.query(User).join(FriendRequest, 
        (FriendRequest.from_user_id == user.id) & (FriendRequest.to_user_id == User.id) & (FriendRequest.status == 'accepted')
    )).all()
    return render_template('social.html', user=user, friend_requests=requests, friends=friends)


@app.route('/api/set_avatar', methods=['POST'])
def set_avatar():
    if 'user_id' not in session:
        return jsonify({'error': 'Not logged in'}), 401
    user = User.query.get(session['user_id'])
    data = request.get_json()
    user.avatar = data.get('avatar', user.avatar)
    try:
        db.session.commit()
        return jsonify({'success': True, 'avatar': user.avatar})
    except:
        db.session.rollback()
        return jsonify({'error': 'Could not update avatar'}), 500


@app.route('/api/update_xp', methods=['POST'])
def update_xp():
    if 'user_id' not in session:
        return jsonify({'error': 'Not logged in'}), 401
    user = User.query.get(session['user_id'])
    data = request.get_json()
    add_xp = data.get('add', 0)
    user.xp += add_xp
    try:
        db.session.commit()
        notif = Notification(user_id=user.id, title='XP Earned!', message=f'You earned {add_xp} XP.', notif_type='acomplishment')
        db.session.add(notif)
        db.session.commit()
        return jsonify({'success': True, 'xp': user.xp})
    except:
        db.session.rollback()
        return jsonify({'error': 'Could not update XP'}), 500


@app.route('/api/friend_request/<int:user_id>', methods=['POST'])
def send_friend_request(user_id):
    if 'user_id' not in session:
        return jsonify({'error': 'Not logged in'}), 401
    current_user = User.query.get(session['user_id'])
    target_user = User.query.get(user_id)
    if not target_user:
        return jsonify({'error': 'User not found'}), 404 
    # Check if already friends or request exists
    existing = FriendRequest.query.filter(
        ((FriendRequest.from_user_id == current_user.id) & (FriendRequest.to_user_id == user_id)) |
        ((FriendRequest.from_user_id == user_id) & (FriendRequest.to_user_id == current_user.id))
    ).first()
    if existing:
        return jsonify({'error': 'Request already exists'}), 400
    try:
        req = FriendRequest(from_user_id=current_user.id, to_user_id=user_id)
        db.session.add(req)
        notif = Notification(user_id=user_id, title='Friend Request', message=f'{current_user.first_name} sent you a friend request.', notif_type='friend_request')
        db.session.add(notif)
        db.session.commit()
        return jsonify({'success': True, 'message': 'Friend request sent'})
    except:
        db.session.rollback()
        return jsonify({'error': 'Could not send request'}), 500


@app.route('/api/friend_request/<int:req_id>/accept', methods=['POST'])
def accept_friend_request(req_id):
    if 'user_id' not in session:
        return jsonify({'error': 'Not logged in'}), 401
    req = FriendRequest.query.get(req_id)
    if not req or req.to_user_id != session['user_id']:
        return jsonify({'error': 'Invalid request'}), 400
    try:
        req.status = 'accepted'
        db.session.commit()
        return jsonify({'success': True})
    except:
        db.session.rollback()
        return jsonify({'error': 'Could not accept request'}), 500


@app.route('/api/friend_request/<int:req_id>/decline', methods=['POST'])
def decline_friend_request(req_id):
    if 'user_id' not in session:
        return jsonify({'error': 'Not logged in'}), 401
    req = FriendRequest.query.get(req_id)
    if not req or req.to_user_id != session['user_id']:
        return jsonify({'error': 'Invalid request'}), 400
    try:
        req.status = 'declined'
        db.session.commit()
        return jsonify({'success': True})
    except:
        db.session.rollback()
        return jsonify({'error': 'Could not decline request'}), 500


@app.route('/api/location_recommendations')
def location_recommendations():
    """Get study recommendations based on user's country/location"""
    if 'user_id' not in session:
        return jsonify({'error': 'Not logged in'}), 401
    
    user = User.query.get(session['user_id'])
    country = user.country or 'Nepal'
    grade = user.grade or '10'
    weak_subject = user.weak_subject or 'Science'
    
    # Country-specific recommendations
    recommendations = {
        'Nepal': {
            'exams': 'NEB Board Exam',
            'curriculum': 'NEB Curriculum',
            'study_hours': '4-5 hours daily',
            'tips': [
                'Focus on NEB question patterns',
                'Practice model answers for essays',
                'Join regional study groups',
                'Use NEB official past papers'
            ],
            'resources': [
                'National Exam Board Official Site',
                'Local educational YouTube channels',
                'Kathmandu Mathematics Institute (KMI)',
                'ASOMI Science Academy'
            ]
        },
        'India': {
            'exams': 'CBSE/ICSE Board Exam',
            'curriculum': 'CBSE/ICSE Curriculum',
            'study_hours': '5-6 hours daily',
            'tips': [
                'Follow NCERT textbooks strictly',
                'Practice board exam patterns',
                'Join local coaching centers for guidance',
                'Use BYJU\'s or Khan Academy'
            ],
            'resources': [
                'NCERT Official Website',
                'CBSE Question Bank',
                'TOP coaching center websites',
                'Indian educational YouTube channels'
            ]
        },
        'Bangladesh': {
            'exams': 'JSC/SSC Board Exam',
            'curriculum': 'Bangladesh Curriculum',
            'study_hours': '4-5 hours daily',
            'tips': [
                'Follow Bangla version of NCERT books',
                'Practice previous year board papers',
                'Join study centers in your district',
                'Use local educational platforms'
            ],
            'resources': [
                'Bangladesh Board of Education',
                'Local educational portals',
                'District coaching institutions',
                'Academic YouTube channels'
            ]
        },
        'Pakistan': {
            'exams': 'Matric/Intermediate Exam',
            'curriculum': 'Pakistan Curriculum',
            'study_hours': '4-5 hours daily',
            'tips': [
                'Follow FBISE guidelines',
                'Practice federal board patterns',
                'Join recognized institutions',
                'Use local study materials'
            ],
            'resources': [
                'FBISE Official Portal',
                'Provincial Board Websites',
                'Pakistan educational channels',
                'Local academic centers'
            ]
        }
    }
    
    # Get location data or default
    location_data = recommendations.get(country, recommendations['Nepal'])
    
    return jsonify({
        'country': country,
        'grade': grade,
        'weak_subject': weak_subject,
        'recommendations': location_data,
        'personalized_tips': [
            f'You\'re in {country} ({location_data["exams"]}). Follow the {location_data["curriculum"]}.',
            f'Dedicate {location_data["study_hours"]} to prepare for {weak_subject}.',
            'Use active recall and spaced repetition for better retention.',
            'Join peer study groups to discuss difficult topics.'
        ]
    })


@app.route('/api/schedule', methods=['GET'])
def get_schedule():
    """Get user's study schedule"""
    if 'user_id' not in session:
        return jsonify({'error': 'Not logged in'}), 401
    
    schedules = StudySchedule.query.filter_by(user_id=session['user_id']).all()
    return jsonify({
        'schedules': [
            {
                'id': s.id,
                'day': s.day,
                'start_time': s.start_time,
                'end_time': s.end_time,
                'subject': s.subject,
                'focus_mode': s.focus_mode
            } for s in schedules
        ]
    })


@app.route('/api/schedule', methods=['POST'])
def save_schedule():
    """Save or update study schedule"""
    if 'user_id' not in session:
        return jsonify({'error': 'Not logged in'}), 401
    
    data = request.get_json()
    user_id = session['user_id']
    
    try:
        # Clear old schedules for this user
        StudySchedule.query.filter_by(user_id=user_id).delete()
        
        # Add new schedules
        schedules = data.get('schedules', [])
        for sched in schedules:
            new_schedule = StudySchedule(
                user_id=user_id,
                day=sched.get('day'),
                start_time=sched.get('start_time'),
                end_time=sched.get('end_time'),
                subject=sched.get('subject'),
                focus_mode=sched.get('focus_mode', False)
            )
            db.session.add(new_schedule)
        
        db.session.commit()
        return jsonify({'success': True, 'message': 'Schedule saved'})
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500


@app.route('/api/preferences', methods=['GET'])
def get_preferences():
    """Get user preferences"""
    if 'user_id' not in session:
        return jsonify({'error': 'Not logged in'}), 401
    
    prefs = UserPreferences.query.filter_by(user_id=session['user_id']).first()
    if not prefs:
        prefs = UserPreferences(user_id=session['user_id'])
        db.session.add(prefs)
        db.session.commit()
    
    return jsonify({
        'notifications_enabled': prefs.notifications_enabled,
        'hourly_news': prefs.hourly_news,
        'achievement_alerts': prefs.achievement_alerts,
        'friend_requests': prefs.friend_requests,
        'study_reminders': prefs.study_reminders,
        'focus_mode_enabled': prefs.focus_mode_enabled,
        'dark_mode': prefs.dark_mode
    })


@app.route('/api/preferences', methods=['POST'])
def save_preferences():
    """Save user preferences"""
    if 'user_id' not in session:
        return jsonify({'error': 'Not logged in'}), 401
    
    data = request.get_json()
    prefs = UserPreferences.query.filter_by(user_id=session['user_id']).first()
    
    if not prefs:
        prefs = UserPreferences(user_id=session['user_id'])
    
    try:
        prefs.notifications_enabled = data.get('notifications_enabled', prefs.notifications_enabled)
        prefs.hourly_news = data.get('hourly_news', prefs.hourly_news)
        prefs.achievement_alerts = data.get('achievement_alerts', prefs.achievement_alerts)
        prefs.friend_requests = data.get('friend_requests', prefs.friend_requests)
        prefs.study_reminders = data.get('study_reminders', prefs.study_reminders)
        prefs.focus_mode_enabled = data.get('focus_mode_enabled', prefs.focus_mode_enabled)
        prefs.dark_mode = data.get('dark_mode', prefs.dark_mode)
        prefs.updated_at = datetime.utcnow()
        
        db.session.add(prefs)
        db.session.commit()
        return jsonify({'success': True, 'message': 'Preferences saved'})
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500




@app.route('/update_profile', methods=['POST'])
def update_profile():
    if 'user_id' not in session:
        flash("Please login to update profile.")
        return redirect(url_for('login'))

    user = User.query.get(session['user_id'])
    if not user:
        flash("User not found.")
        return redirect(url_for('login'))

    # Currently only updating bio from the modal; extend as needed
    bio = request.form.get('bio')
    if bio is not None:
        user.bio = bio

    try:
        db.session.commit()
        flash("Profile updated successfully.")
    except Exception:
        db.session.rollback()
        flash("Could not update profile. Please try again.")

    return redirect(url_for('home'))


# --- SOCKET.IO EVENTS ---
@socketio.on('join')
def on_join(data):
    room = data.get('room')
    username = data.get('username')
    if room:
        join_room(room)
        emit('status', {'msg': f"{username} has joined {room}."}, room=room)


@socketio.on('leave')
def on_leave(data):
    room = data.get('room')
    username = data.get('username')
    if room:
        leave_room(room)
        emit('status', {'msg': f"{username} has left {room}."}, room=room)


@socketio.on('chat_message')
def handle_chat_message(data):
    room = data.get('room')
    msg = data.get('msg')
    username = data.get('username')
    if room and msg:
        emit('chat_message', {'username': username, 'msg': msg, 'time': datetime.utcnow().isoformat()}, room=room)

@app.route('/leaderboard')
def leaderboard():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    # Global leaderboard - top 100 users
    global_leaders = User.query.order_by(User.xp.desc()).limit(100).all()
    
    # Friends leaderboard
    user = User.query.get(session['user_id'])
    friends = db.session.query(User).join(FriendRequest, 
        (FriendRequest.to_user_id == user.id) & (FriendRequest.from_user_id == User.id) & (FriendRequest.status == 'accepted')
    ).union(
        db.session.query(User).join(FriendRequest, 
        (FriendRequest.from_user_id == user.id) & (FriendRequest.to_user_id == User.id) & (FriendRequest.status == 'accepted')
    )).all()
    friends_with_xp = sorted(friends, key=lambda x: x.xp, reverse=True)
    
    # User's rank
    user_rank = db.session.query(db.func.count(User.id)).filter(User.xp > user.xp).scalar() + 1
    
    return render_template('leaderboard.html', global_leaders=global_leaders, 
                         friends_leaders=friends_with_xp, user_rank=user_rank, user=user)


@app.route('/analytics')
def analytics():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    user = User.query.get(session['user_id'])
    
    # Get study analytics for last 30 days
    from datetime import timedelta
    thirty_days_ago = datetime.utcnow() - timedelta(days=30)
    analytics_data = StudyAnalytics.query.filter(
        StudyAnalytics.user_id == user.id,
        StudyAnalytics.study_date >= thirty_days_ago
    ).order_by(StudyAnalytics.study_date).all()
    
    # Calculate statistics
    total_study_minutes = sum(a.session_duration_minutes or 0 for a in analytics_data)
    total_xp_earned = sum(a.xp_earned or 0 for a in analytics_data)
    avg_quiz_score = sum(a.quiz_score or 0 for a in analytics_data) / max(len([a for a in analytics_data if a.quiz_score]), 1)
    
    # Subject wise breakdown
    subject_stats = {}
    for a in analytics_data:
        if a.subject:
            if a.subject not in subject_stats:
                subject_stats[a.subject] = {'minutes': 0, 'count': 0}
            subject_stats[a.subject]['minutes'] += a.session_duration_minutes or 0
            subject_stats[a.subject]['count'] += 1
    
    # Get study streak
    streak = StudyStreak.query.filter_by(user_id=user.id).first()
    if not streak:
        streak = StudyStreak(user_id=user.id)
        db.session.add(streak)
        db.session.commit()
    
    return render_template('analytics.html', user=user, daily_activity=analytics_data,
                         total_minutes=total_study_minutes, total_xp=total_xp_earned,
                         avg_quiz_score=int(avg_quiz_score), subject_stats=subject_stats,
                         current_streak=streak.current_streak if streak else 0,
                         best_streak=streak.longest_streak if streak else 0)


@app.route('/api/daily_challenges')
def get_daily_challenges():
    if 'user_id' not in session:
        return jsonify({'error': 'Not logged in'}), 401
    
    user = User.query.get(session['user_id'])
    
    # Get today's challenges
    today = datetime.utcnow().date()
    challenges = DailyChallenge.query.filter(
        DailyChallenge.user_id == user.id,
        db.func.date(DailyChallenge.created_at) == today
    ).all()
    
    # If no challenges exist for today, create them
    if not challenges:
        challenge_list = [
            {'type': 'quiz', 'name': 'Complete 5 quiz questions', 'xp': 50},
            {'type': 'study', 'name': f'Study {user.weak_subject} for 30 minutes', 'xp': 75},
            {'type': 'game', 'name': 'Win a multiplayer game', 'xp': 60},
        ]
        for ch in challenge_list:
            challenge = DailyChallenge(
                user_id=user.id,
                challenge_type=ch['type'],
                challenge_name=ch['name'],
                xp_reward=ch['xp']
            )
            db.session.add(challenge)
        db.session.commit()
        challenges = DailyChallenge.query.filter(
            DailyChallenge.user_id == user.id,
            db.func.date(DailyChallenge.created_at) == today
        ).all()
    
    return jsonify({
        'challenges': [
            {
                'id': c.id,
                'name': c.challenge_name,
                'type': c.challenge_type,
                'xp': c.xp_reward,
                'completed': c.completed
            } for c in challenges
        ]
    })


@app.route('/api/complete_challenge/<int:challenge_id>', methods=['POST'])
def complete_challenge(challenge_id):
    if 'user_id' not in session:
        return jsonify({'error': 'Not logged in'}), 401
    
    challenge = DailyChallenge.query.get(challenge_id)
    if not challenge or challenge.user_id != session['user_id']:
        return jsonify({'error': 'Invalid challenge'}), 400
    
    try:
        user = User.query.get(session['user_id'])
        challenge.completed = True
        challenge.completed_at = datetime.utcnow()
        user.xp += challenge.xp_reward
        
        # Update study streak
        streak = StudyStreak.query.filter_by(user_id=user.id).first()
        if not streak:
            streak = StudyStreak(user_id=user.id, current_streak=1, longest_streak=1)
            db.session.add(streak)
        else:
            today = datetime.utcnow().date()
            last_date = streak.last_study_date.date() if streak.last_study_date else None
            if last_date != today:
                yesterday = today - timedelta(days=1)
                if last_date == yesterday:
                    streak.current_streak += 1
                    streak.longest_streak = max(streak.longest_streak, streak.current_streak)
                else:
                    streak.current_streak = 1
            streak.last_study_date = datetime.utcnow()
        
        db.session.commit()
        return jsonify({'success': True, 'xp_earned': challenge.xp_reward, 'total_xp': user.xp})
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500


@app.route('/api/achievements')
def get_achievements():
    if 'user_id' not in session:
        return jsonify({'error': 'Not logged in'}), 401
    
    achievements = Achievement.query.filter_by(user_id=session['user_id']).all()
    return jsonify({
        'achievements': [
            {
                'name': a.badge_name,
                'emoji': a.badge_emoji,
                'description': a.description,
                'earned_at': a.earned_at.isoformat()
            } for a in achievements
        ]
    })


@app.route('/api/log_study_session', methods=['POST'])
def log_study_session():
    if 'user_id' not in session:
        return jsonify({'error': 'Not logged in'}), 401
    
    data = request.get_json()
    user = User.query.get(session['user_id'])
    
    try:
        analytics = StudyAnalytics(
            user_id=user.id,
            subject=data.get('subject'),
            session_duration_minutes=int(data.get('duration_minutes', 0)),
            xp_earned=int(data.get('xp_earned', 0)),
            quiz_score=int(data.get('quiz_score', 0)) if data.get('quiz_score') else None
        )
        
        user.xp += int(data.get('xp_earned', 0))
        
        db.session.add(analytics)
        db.session.commit()
        return jsonify({'success': True, 'total_xp': user.xp})
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500


@app.route('/api/leaderboard_data')
def leaderboard_data():
    """API endpoint for leaderboard updates"""
    if 'user_id' not in session:
        return jsonify({'error': 'Not logged in'}), 401
    
    user = User.query.get(session['user_id'])
    
    # Get global top 50
    global_top = db.session.query(User).order_by(User.xp.desc()).limit(50).all()
    global_data = [
        {
            'rank': i + 1,
            'username': u.username,
            'xp': u.xp,
            'avatar': u.avatar,
            'is_user': u.id == user.id
        } for i, u in enumerate(global_top)
    ]
    
    # User's current rank
    user_rank = db.session.query(db.func.count(User.id)).filter(User.xp > user.xp).scalar() + 1
    
    return jsonify({
        'global_leaderboard': global_data,
        'user_rank': user_rank,
        'user_xp': user.xp
    })


@app.route('/api/study_groups')
def get_study_groups():
    if 'user_id' not in session:
        return jsonify({'error': 'Not logged in'}), 401
    
    # Get available study groups
    groups = StudyGroup.query.order_by(StudyGroup.created_at.desc()).limit(20).all()
    
    return jsonify({
        'groups': [
            {
                'id': g.id,
                'name': g.group_name,
                'subject': g.subject,
                'creator': g.creator.username,
                'members': g.member_count,
                'description': g.description
            } for g in groups
        ]
    })


@app.route('/api/create_study_group', methods=['POST'])
def create_study_group():
    if 'user_id' not in session:
        return jsonify({'error': 'Not logged in'}), 401
    
    data = request.get_json()
    try:
        group = StudyGroup(
            creator_id=session['user_id'],
            group_name=data.get('group_name'),
            description=data.get('description'),
            subject=data.get('subject')
        )
        db.session.add(group)
        db.session.commit()
        return jsonify({'success': True, 'group_id': group.id})
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500


# Insert before SOCKET.IO EVENTS section
@app.route('/schedule')
def schedule():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    return render_template('schedule.html')


@app.route('/challenges')
def challenges():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    return render_template('challenges.html')


# --- SOCKET.IO EVENTS ---
@socketio.on('join')
def on_join(data):
    room = data.get('room')
    username = data.get('username')
    if room:
        join_room(room)
        emit('status', {'msg': f"{username} has joined {room}."}, room=room)


@socketio.on('leave')
def on_leave(data):
    room = data.get('room')
    username = data.get('username')
    if room:
        leave_room(room)
        emit('status', {'msg': f"{username} has left {room}."}, room=room)


@socketio.on('chat_message')
def handle_chat_message(data):
    room = data.get('room')
    msg = data.get('msg')
    username = data.get('username')
    if room and msg:
        emit('chat_message', {'username': username, 'msg': msg, 'time': datetime.utcnow().isoformat()}, room=room)


if __name__ == '__main__':
    # Ensure DB exists
    with app.app_context():
        db.create_all()

    # Use SocketIO runner if available so real-time features work
    socketio.run(app, debug=True)
    socketio.run(app, debug=True)