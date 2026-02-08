# 🚀 SmartStudy Ultra - Complete Learning Platform

A comprehensive, **gamified study platform** designed to help students excel with intelligent scheduling, real-time collaboration, and adaptive learning experiences.

---

## ✨ **Key Features**

### 🎓 **Core Learning System**
- **AI-Powered Quiz Generator** - Auto-generate MCQ quizzes based on topics
- **Smart Study Scheduling** - Weekly planner with focus mode and subject-based time blocks
- **Location-Based Recommendations** - Country-specific curriculum guidance (Nepal, India, Bangladesh, Pakistan)
- **Focus Mode Settings** - Website blocklist, Pomodoro timers, break reminders

### 🏆 **Gamification Engine**
- **Leaderboard System** - Global and friends-based ranking
- **Achievement Badges** - Unlock badges for milestones
- **Daily Challenges** - 3 personalized challenges for +50-75 XP per day
- **Study Streaks** - Track consecutive study days (current & best)
- **XP & Leveling** - Earn XP from challenges, quizzes, and study sessions

### 📊 **Analytics & Progress**
- **Study Analytics Dashboard** - Last 30 days of study data
- **Subject Breakdown** - Time spent per subject with visualizations
- **Performance Metrics** - Average quiz scores, total study hours, XP earned
- **Activity History** - Daily study session logs with scores

### 👥 **Social & Collaboration**
- **Friend System** - Search users, send/accept friend requests
- **Real-Time Chat** - Room-based messaging with Socket.IO
- **Study Groups** - Create/join collaborative study groups
- **Online Status** - See when friends are studying
- **Group Video Calls** - Jitsi integration for live study sessions

### 🎮 **Interactive Games**
- **Puzzle Solver** - 4x4 sliding puzzle with shuffle and solve awards XP
- **Word Guess** - Multiplayer word guessing game with live competition
- **Leaderboard Rewards** - Games award XP toward ranking

### 📱 **Advanced Settings**
- **Notification Preferences** - Toggle news, achievements, friends, study reminders
- **Schedule Management** - Save weekly study plans by subject
- **Dark Mode & Themes** - Optimized for focus and eye comfort
- **Profile Customization** - Avatar selection, bio, weak subject tracking

---

## 🗄️ **Database Models**

```
User (auth + profile + XP tracking)
├─ FriendRequest (friend system)
├─ Notification (in-app notifications)
├─ StudySchedule (weekly planning)
├─ UserPreferences (settings)
├─ Achievement (badges)
├─ DailyChallenge (daily missions)
├─ StudyStreak (consistency tracking)
├─ StudyAnalytics (performance data)
└─ StudyGroup (collaboration)
```

---

## 🔗 **Core API Endpoints**

### **Leaderboard & Ranking**
- `GET /leaderboard` - View global & friends leaderboard
- `GET /api/leaderboard_data` - Real-time leaderboard updates

### **Daily Challenges**
- `GET /api/daily_challenges` - Get today's 3 challenges
- `POST /api/complete_challenge/<id>` - Mark challenge complete (+XP)

### **Analytics**
- `GET /analytics` - View 30-day analytics dashboard
- `POST /api/log_study_session` - Log study session with duration & score

### **Achievements**
- `GET /api/achievements` - List user's unlocked badges

### **Study Management**
- `GET/POST /api/schedule` - Manage weekly study schedule
- `GET/POST /api/preferences` - Save notification & focus preferences
- `GET /api/location_recommendations` - Get curriculum recommendations

### **Social & Groups**
- `GET/POST /api/study_groups` - Browse/create study groups
- `POST /api/send_friend_request` - Send friend request
- `POST /api/friend_request/<id>/accept` - Accept friend request
- `POST /api/set_avatar` - Change profile avatar

---

## 📁 **File Structure**

```
SmartStudy_Platform/
├── app.py                          # Main Flask app w/ routes & models
├── requirements.txt                # Python dependencies
├── smartstudy.db                   # SQLite database
├── templates/
│   ├── base.html                   # Master template with sidebar
│   ├── index.html                  # Landing page
│   ├── login.html / register.html   # Auth pages
│   ├── home.html                   # Dashboard with news feed
│   ├── dashboard.html              # User stats overview
│   ├── leaderboard.html            # Global & friends ranking ⭐
│   ├── analytics.html              # 30-day performance data ⭐
│   ├── challenges.html             # Daily challenge interface ⭐
│   ├── quiz.html                   # AI quiz generator
│   ├── games.html                  # Game selection
│   ├── puzzle.html / word_guess.html # Game implementations
│   ├── social.html                 # Friend list & chat
│   ├── chat.html                   # Room-based messaging
│   ├── group_video.html            # Jitsi video integration
│   ├── settings.html               # Profile, schedule, preferences
│   ├── skills.html                 # Weak subject tracking
│   └── schedule.html               # Study planner
└── static/
    └── css/style.css               # Global styles
```

---

## 🚀 **Getting Started**

### **Installation**
```bash
# 1. Navigate to project
cd "c:/johns team/SmartStudy_Platform"

# 2. Install dependencies
pip install -r requirements.txt

# 3. Run application
python app.py

# 4. Open browser
# http://localhost:5000
```

### **First Steps**
1. **Register** with username, email, weak subject, and country
2. **Complete daily challenges** → Earn XP and build streaks
3. **Set up study schedule** in Settings → Track with Focus Mode
4. **Track progress** via Analytics dashboard
5. **Compete** on Leaderboard with global & friends
6. **Connect with friends** → Study groups & real-time chat

---

## 💡 **How Features Work**

### **🎯 Daily Challenges System**
Every day, users receive 3 personalized challenges:
- **Quiz**: Complete 5 questions (+50 XP)
- **Study**: Study your weak subject for 30 mins (+75 XP)  
- **Game**: Win a multiplayer game (+60 XP)

**Daily earning potential**: +185 XP → **~65k XP/year** → **Level 65!**

### **🔥 Study Streak Tracking**
- Tracks **consecutive study days**
- Records **best streak**
- Unlocks achievements at 7, 30, 100-day milestones
- Motivates **daily engagement**

### **📈 Analytics Deep Dive**
- Last 30 days of study data
- Subject breakdown with time allocation
- Quiz performance trending
- XP earning rate analysis
- Session history with timestamps

### **🌍 Location-Smart Recommendations**
Platform provides regional curriculum guidance:
- **Nepal** → NEB Board exam focus
- **India** → CBSE/ICSE curriculum
- **Bangladesh** → JSC/SSC exams
- **Pakistan** → Federal board exams

Personalized tips: *"Dedicate 4-5 hours daily to {{weak_subject}}"*

---

## 🔧 **Technology Stack**

| Component | Technology |
|-----------|-----------|
| **Backend** | Flask 2.2, Flask-SQLAlchemy 3.0, Flask-Migrate |
| **Database** | SQLite 3 |
| **Frontend** | Jinja2, HTML5, CSS3, Vanilla JavaScript |
| **Real-Time** | Socket.IO v6.0 (Chat, Games) |
| **Authentication** | pbkdf2:sha256 password hashing |
| **Video Calls** | Jitsi Meet (embedded) |
| **Icons** | Font Awesome 6.4 |

---

## 📊 **Platform Statistics**

- **15+ Main Routes** for core functionality
- **20+ API Endpoints** for data operations
- **9 Database Models** for comprehensive tracking
- **7 Game/Quiz Features** for engagement
- **4+ Countries** supported with localized content
- **Real-time multiplayer** via Socket.IO

---

## 🎮 **Complete User Journey**

```
Registration & Auth
               ↓
         Home Page (Sticky News)
         /      |      \
      Daily   Dashboard  Analytics
    Challenges   Stats    Progress
         |       |          |
         ↓       ↓          ↓
    Earn XP  Track Time  Study Insights
         |       |          |
         └───→ Leaderboard ←─┘
              (Global & Friends)
                    ↓
         Compete & Build Streaks
         │
         ├→ Games (Puzzle, Word Guess)
         ├→ Quizzes (AI-Generated)
         ├→ Study Groups
         ├→ Real-time Chat
         └→ Video Calls
```

---

## 🎯 **Success Metrics**

A student using SmartStudy Ultra can:
- ✅ **Complete 3 daily challenges** = +185 XP/day
- ✅ **Study 2 hours/week** tracked in analytics
- ✅ **Reach Level 10** in ~2 weeks
- ✅ **Build a 30-day streak** for major motivation
- ✅ **Improve grades** with curriculum guidance
- ✅ **Study with friends** collaboratively

---

## 🎁 **XP Earning System**

| Activity | XP |
|----------|-----|
| Daily Challenge | +50-75 |
| Winning Game | +60-100 |
| Completing Quiz | +30-50 |
| Study Session Log | +10-30 |
| Friend Acceptance | +5 |
| **Daily Potential** | **+185** |

---

## 🔮 **Future Roadmap**

- [ ] AI learning path recommendations
- [ ] Voice-based quiz with speech recognition
- [ ] Offline mode with data sync
- [ ] Mobile app (React Native)
- [ ] Mentor-mentee marketplace
- [ ] Scholarship matching
- [ ] School integration API
- [ ] Live tutoring platform

---

## 📝 **Installation Requirements**

```
Flask>=2.2.0
Flask-SQLAlchemy>=3.0.0
Flask-Migrate>=4.0.0
Flask-SocketIO>=6.0.0
Werkzeug>=2.2.0
python-socketio>=6.0.0
```

To install: `pip install -r requirements.txt`

---

## 🤝 **Support & Contribution**

Found a bug? Have a feature request?
- Create an issue with details
- Test with fresh database: Delete `smartstudy.db` and rerun `app.py`
- Check Socket.IO connection in DevTools (Network tab)
- Clear cache if CSS doesn't update

---

## 📄 **License**

Built with ❤️ for students worldwide. MIT Open Source License.

---

**SmartStudy Ultra - Where Learning Meets Gaming! 🚀📚**

### 3. Create Account

- Visit landing page
- Register with email/username
- Login
- Explore home, games, social, and settings

## Architecture

**Backend**: Flask + SQLAlchemy + Socket.IO
**Database**: SQLite (User, FriendRequest, Notification models)
**Frontend**: Jinja2 templates with Chart CSS

## Key Routes

/login, /register - Auth
/home - Search & quiz generator  
/dashboard - Stats
/games, /games/puzzle, /games/word-guess - Games
/social - Friends, chat, avatars
/chat, /group-video - Real-time
/settings - Profile editing
/notifications - Activity log

## API Endpoints

POST /api/set_avatar - Update avatar
POST /api/update_xp - Add XP
POST /api/friend_request/<user_id> - Send request
POST /api/friend_request/<req_id>/accept - Accept
POST /api/friend_request/<req_id>/decline - Decline
