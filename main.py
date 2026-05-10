# main.py

import tkinter as tk
from tkinter import messagebox
import random
import json
import time
import threading

# Import all data from the game_data.py file
from game_data import (
    QUIZ_QUESTIONS, CHALLENGES, ACHIEVEMENTS, MINIGAMES,
    SEED_SOWER_DATA, RIVER_CLEANUP_RECYCLABLE_ITEMS, RIVER_CLEANUP_NON_RECYCLABLE_ITEMS,
    RECYCLING_CATEGORIES, RECYCLING_PUZZLE_POINTS,
    ECO_RUNNER_DATA, DEFAULT_USER_DATA, TEACHER_DATA
)

class EcoQuestApp:
    def __init__(self, master):
        self.master = master
        master.title("EcoQuest: A Fun Adventure!")
        master.geometry("800x600")
        master.configure(bg="#e0f7fa")

        self.user_data_file = "user_data.json"
        self.user_data = self.load_user_data_from_file()
        self.current_user = None
        self.current_user_role = None
        self.animation_id = None

        self.create_login_page()

    # --- User Data Persistence ---
    def load_user_data_from_file(self):
        try:
            with open(self.user_data_file, 'r') as f:
                data = json.load(f)
                for user_data in data.values():
                    if 'unlocked_achievements' in user_data:
                        user_data['unlocked_achievements'] = set(user_data['unlocked_achievements'])
                    if 'completed_challenges' in user_data:
                        user_data['completed_challenges'] = set(user_data['completed_challenges'])
                    if 'minigame_completions' in user_data:
                        user_data['minigame_completions'] = set(user_data['minigame_completions'])
                    if 'quiz_questions_asked' in user_data:
                        user_data['quiz_questions_asked'] = set(user_data['quiz_questions_asked'])
                return data
        except (FileNotFoundError, json.JSONDecodeError):
            return {}
    
    def save_user_data_to_file(self):
        serializable_data = self.user_data.copy()
        for user_data in serializable_data.values():
            if 'unlocked_achievements' in user_data:
                user_data['unlocked_achievements'] = list(user_data['unlocked_achievements'])
            if 'completed_challenges' in user_data:
                user_data['completed_challenges'] = list(user_data['completed_challenges'])
            if 'minigame_completions' in user_data:
                user_data['minigame_completions'] = list(user_data['minigame_completions'])
            if 'quiz_questions_asked' in user_data:
                user_data['quiz_questions_asked'] = list(user_data['quiz_questions_asked'])
        with open(self.user_data_file, 'w') as f:
            json.dump(serializable_data, f, indent=4)

    # --- Initial Pages and Navigation ---
    def create_login_page(self):
        self.clear_frame()
        self.login_frame = tk.Frame(self.master, padx=50, pady=50, bg="#e0f7fa")
        self.login_frame.pack(expand=True, fill="both")

        tk.Label(self.login_frame, text="EcoQuest Login 🌳", font=("Comic Sans MS", 28, "bold"), bg="#e0f7fa", fg="#004d40").pack(pady=20)
        
        tk.Label(self.login_frame, text="Username:", font=("Comic Sans MS", 16), bg="#e0f7fa", fg="#004d40").pack(pady=5)
        self.username_entry = tk.Entry(self.login_frame, font=("Comic Sans MS", 14), bd=2, relief="groove")
        self.username_entry.pack(pady=5)

        tk.Label(self.login_frame, text="Password:", font=("Comic Sans MS", 16), bg="#e0f7fa", fg="#004d40").pack(pady=5)
        self.password_entry = tk.Entry(self.login_frame, show="*", font=("Comic Sans MS", 14), bd=2, relief="groove")
        self.password_entry.pack(pady=5)

        button_frame = tk.Frame(self.login_frame, bg="#e0f7fa")
        button_frame.pack(pady=20)
        
        tk.Button(button_frame, text="Student Login", font=("Comic Sans MS", 14), bg="#66bb6a", fg="white", activebackground="#43a047", command=lambda: self.check_login('student')).pack(side="left", padx=10)
        tk.Button(button_frame, text="Teacher Login", font=("Comic Sans MS", 14), bg="#ffcc80", fg="#795548", activebackground="#ffb347", command=lambda: self.check_login('teacher')).pack(side="left", padx=10)
        
        # Updated to give options for both student and teacher registration
        register_frame = tk.Frame(self.login_frame, bg="#e0f7fa")
        register_frame.pack(pady=10)
        tk.Button(register_frame, text="Register New Student", font=("Comic Sans MS", 12), bg="#b0e0e6", fg="#004d40", activebackground="#87ceeb", command=lambda: self.create_registration_page('student')).pack(side="left", padx=5)
        tk.Button(register_frame, text="Register New Teacher", font=("Comic Sans MS", 12), bg="#b0e0e6", fg="#004d40", activebackground="#87ceeb", command=lambda: self.create_registration_page('teacher')).pack(side="right", padx=5)

    def create_registration_page(self, user_type):
        self.clear_frame()
        self.reg_frame = tk.Frame(self.master, padx=50, pady=50, bg="#e0f7fa")
        self.reg_frame.pack(expand=True, fill="both")

        tk.Label(self.reg_frame, text=f"Register New {user_type.capitalize()} 📝", font=("Comic Sans MS", 28, "bold"), bg="#e0f7fa", fg="#004d40").pack(pady=20)
        
        tk.Label(self.reg_frame, text="New Username:", font=("Comic Sans MS", 16), bg="#e0f7fa", fg="#004d40").pack(pady=5)
        self.new_username_entry = tk.Entry(self.reg_frame, font=("Comic Sans MS", 14), bd=2, relief="groove")
        self.new_username_entry.pack(pady=5)

        tk.Label(self.reg_frame, text="New Password:", font=("Comic Sans MS", 16), bg="#e0f7fa", fg="#004d40").pack(pady=5)
        self.new_password_entry = tk.Entry(self.reg_frame, show="*", font=("Comic Sans MS", 14), bd=2, relief="groove")
        self.new_password_entry.pack(pady=5)

        tk.Button(self.reg_frame, text="Create Account", font=("Comic Sans MS", 16), bg="#66bb6a", fg="white", command=lambda: self.register_user(user_type)).pack(pady=20, ipadx=20)
        tk.Button(self.reg_frame, text="Back to Login", font=("Comic Sans MS", 12), command=self.create_login_page).pack(pady=10)

    def register_user(self, user_type):
        username = self.new_username_entry.get()
        password = self.new_password_entry.get()

        if not username or not password:
            messagebox.showerror("Error", "Username and password cannot be empty.")
            return
        
        # Check if username exists in either student or teacher data
        if username in self.user_data or username in TEACHER_DATA:
            messagebox.showerror("Error", "Username already exists. Please choose another.")
            return

        if user_type == 'student':
            new_user_data = DEFAULT_USER_DATA.copy()
            new_user_data['password'] = password
            new_user_data['role'] = 'student'  # Added role key
            self.user_data[username] = new_user_data
            self.save_user_data_to_file()
            messagebox.showinfo("Success", "Student account created successfully! You can now log in.")
        elif user_type == 'teacher':
            TEACHER_DATA[username] = password
            messagebox.showinfo("Success", "Teacher account created successfully! You can now log in.")

        self.create_login_page()


    def check_login(self, role):
        username = self.username_entry.get()
        password = self.password_entry.get()

        if role == 'teacher':
            # Check the new teacher data structure
            if username in TEACHER_DATA and TEACHER_DATA[username] == password:
                self.current_user = username
                self.current_user_role = "teacher"
                self.login_frame.destroy()
                self.create_teacher_dashboard()
            else:
                messagebox.showerror("Login Failed", "Invalid teacher username or password.")
        
        elif role == 'student':
            if self.user_data.get(username) and self.user_data[username]['password'] == password:
                self.current_user = username
                self.current_user_role = "student"
                self.load_user_specific_data()
                self.login_frame.destroy()
                self.create_welcome_page()
            else:
                messagebox.showerror("Login Failed", "Invalid student username or password.")
        else:
            messagebox.showerror("Error", "Invalid login role specified.")


    def load_user_specific_data(self):
        data = self.user_data.get(self.current_user)
        if data:
            self.user_points = data.get('points', 0)
            self.user_level = data.get('level', "Level 1")
            self.unlocked_achievements = set(data.get('unlocked_achievements', []))
            self.completed_challenges = set(data.get('completed_challenges', []))
            self.minigame_completions = set(data.get('minigame_completions', []))
            self.quiz_questions_asked = set(data.get('quiz_questions_asked', []))
            self.correct_quiz_answers = data.get('correct_quiz_answers', 0)

    def save_user_specific_data(self):
        if self.current_user and self.current_user_role == "student":
            self.user_data[self.current_user]['points'] = self.user_points
            self.user_data[self.current_user]['level'] = self.user_level
            self.user_data[self.current_user]['unlocked_achievements'] = list(self.unlocked_achievements)
            self.user_data[self.current_user]['completed_challenges'] = list(self.completed_challenges)
            self.user_data[self.current_user]['minigame_completions'] = list(self.minigame_completions)
            self.user_data[self.current_user]['quiz_questions_asked'] = list(self.quiz_questions_asked)
            self.user_data[self.current_user]['correct_quiz_answers'] = self.correct_quiz_answers
            self.save_user_data_to_file()

    # --- Teacher Dashboard ---
    def create_teacher_dashboard(self):
        self.clear_frame()
        self.teacher_frame = tk.Frame(self.master, bg="#eafaf1", padx=20, pady=20)
        self.teacher_frame.pack(expand=True, fill="both")

        tk.Label(self.teacher_frame, text="Teacher Dashboard 🧑‍🏫", font=("Comic Sans MS", 28, "bold"), bg="#eafaf1", fg="#004d40").pack(pady=10)
        tk.Label(self.teacher_frame, text="Select a student to view their progress.", font=("Comic Sans MS", 14), bg="#eafaf1", fg="#37474f").pack(pady=5)
        
        student_list_frame = tk.Frame(self.teacher_frame, bg="#eafaf1")
        student_list_frame.pack(pady=20)

        students = [user for user, data in self.user_data.items() if data.get("role", "student") == "student"]

        if not students:
            tk.Label(student_list_frame, text="No student accounts found.", font=("Comic Sans MS", 12), bg="#eafaf1").pack()
        else:
            for student in students:
                btn = tk.Button(student_list_frame, text=student, font=("Comic Sans MS", 16, "bold"), bg="#ffcc80", fg="#795548", 
                                command=lambda s=student: self.show_student_progress(s))
                btn.pack(pady=5, ipadx=20)
        
        tk.Button(self.teacher_frame, text="Logout", font=("Comic Sans MS", 12), command=self.create_login_page).pack(pady=20)

    def show_student_progress(self, student_name):
        student_data = self.user_data.get(student_name)
        if not student_data:
            messagebox.showerror("Error", "Student data not found.")
            return

        progress_window = tk.Toplevel(self.master)
        progress_window.title(f"Progress Report: {student_name}")
        progress_window.geometry("600x600")
        progress_window.configure(bg="#fffde7")

        tk.Label(progress_window, text=f"📊 {student_name}'s Progress 📊", font=("Comic Sans MS", 24, "bold"), bg="#fffde7").pack(pady=10)
        
        points = student_data.get('points', 0)
        level = student_data.get('level', "Level 1")
        
        tk.Label(progress_window, text=f"• Total Points: {points} ✨", font=("Comic Sans MS", 16), bg="#fffde7", fg="#43a047").pack(pady=5, anchor="w", padx=20)
        tk.Label(progress_window, text=f"• Current Level: {level}", font=("Comic Sans MS", 16), bg="#fffde7", fg="#43a047").pack(pady=5, anchor="w", padx=20)

        challenges_frame = tk.LabelFrame(progress_window, text="✅ Completed Challenges", font=("Comic Sans MS", 14, "bold"), bg="#e8f5e9", fg="#1b5e20", padx=10, pady=10)
        challenges_frame.pack(fill="x", padx=20, pady=10)
        completed_challenges = student_data.get('completed_challenges', [])
        if completed_challenges:
            for challenge in completed_challenges:
                tk.Label(challenges_frame, text=f"• {challenge}", font=("Comic Sans MS", 12), bg="#e8f5e9").pack(anchor="w")
        else:
            tk.Label(challenges_frame, text="No challenges completed yet.", font=("Comic Sans MS", 12, "italic"), bg="#e8f5e9").pack()
        
        achievements_frame = tk.LabelFrame(progress_window, text="🏅 Unlocked Achievements", font=("Comic Sans MS", 14, "bold"), bg="#e8f5e9", fg="#1b5e20", padx=10, pady=10)
        achievements_frame.pack(fill="x", padx=20, pady=10)
        unlocked_achievements = student_data.get('unlocked_achievements', [])
        if unlocked_achievements:
            for achievement in unlocked_achievements:
                tk.Label(achievements_frame, text=f"• {achievement}", font=("Comic Sans MS", 12), bg="#e8f5e9").pack(anchor="w")
        else:
            tk.Label(achievements_frame, text="No achievements unlocked yet.", font=("Comic Sans MS", 12, "italic"), bg="#e8f5e9").pack()

        tk.Button(progress_window, text="Close", font=("Comic Sans MS", 12), command=progress_window.destroy).pack(pady=20)

    # --- Student Game Pages (remaining methods are the same as before) ---
    def create_welcome_page(self):
        self.clear_frame()
        self.welcome_frame = tk.Frame(self.master, bg="#80cbc4", padx=20, pady=20)
        self.welcome_frame.pack(expand=True, fill="both")

        tk.Label(self.welcome_frame, text=f"Welcome, {self.current_user}!", font=("Comic Sans MS", 28, "bold"), bg="#80cbc4", fg="white").pack(pady=20)
        tk.Label(self.welcome_frame, text="Let's start your Eco-Adventure!", font=("Comic Sans MS", 18), bg="#80cbc4", fg="white").pack(pady=10)
        
        self.animation_label = tk.Label(self.welcome_frame, text="🌱", font=("Comic Sans MS", 50), bg="#80cbc4")
        self.animation_label.pack(pady=30)
        self.animate_welcome(0)
        
        tk.Button(self.welcome_frame, text="Start Your Journey!", font=("Comic Sans MS", 16, "bold"), bg="#66bb6a", fg="white", activebackground="#43a047", command=self.create_level_selection_page).pack(pady=40, ipadx=20)


    def animate_welcome(self, frame):
        if self.animation_label.winfo_exists():
            emojis = ["🌱", "🌿", "🌳", "🌎"]
            self.animation_label.config(text=emojis[frame % len(emojis)])
            self.animation_id = self.master.after(500, self.animate_welcome, frame + 1)
        else:
            self.cancel_animation()
            
    def cancel_animation(self):
        if self.animation_id:
            self.master.after_cancel(self.animation_id)
            self.animation_id = None

    def create_level_selection_page(self):
        self.cancel_animation()
        self.clear_frame()
        self.level_frame = tk.Frame(self.master, bg="#e0f7fa", padx=50, pady=50)
        self.level_frame.pack(expand=True, fill="both")

        tk.Label(self.level_frame, text="Choose Your Adventure Level!", font=("Comic Sans MS", 24, "bold"), bg="#e0f7fa", fg="#004d40").pack(pady=20)
        
        levels_map = {
            "Level 1": "Ages 5-8",
            "Level 2": "Ages 9-12",
            "Level 3": "Ages 13+"
        }

        for level, age_range in levels_map.items():
            btn_text = f"{level} ({age_range})"
            tk.Button(self.level_frame, text=btn_text, font=("Comic Sans MS", 18, "bold"), bg="#ffcc80", fg="#795548", command=lambda l=level: self.start_game(l)).pack(pady=10, ipadx=40, ipady=10)
        
        tk.Button(self.level_frame, text="Back to Login", font=("Comic Sans MS", 12), command=self.create_login_page).pack(pady=20)

    def start_game(self, level):
        self.user_level = level
        self.level_frame.destroy()
        self.create_main_game_page()

    def create_main_game_page(self):
        self.clear_frame()
        self.master_frame = tk.Frame(self.master, bg="#e0f7fa")
        self.master_frame.pack(expand=True, fill="both")

        profile_frame = tk.Frame(self.master_frame, padx=10, pady=10, bg="#c8e6c9")
        profile_frame.pack(fill="x")

        self.points_label = tk.Label(profile_frame, text=f"Points: {self.user_points} ✨", font=("Comic Sans MS", 16, "bold"), bg="#c8e6c9", fg="#1b5e20")
        self.points_label.pack(side="left", padx=10)
        
        self.welcome_label = tk.Label(profile_frame, text=f"Welcome, {self.current_user}!", font=("Comic Sans MS", 16), bg="#c8e6c9", fg="#37474f")
        self.welcome_label.pack(side="right", padx=10)

        self.content_frame = tk.Frame(self.master_frame, padx=20, pady=20, bg="#e0f7fa")
        self.content_frame.pack(expand=True, fill="both")

        self.tab_control = tk.Frame(self.content_frame, bg="#e0f7fa")
        self.tab_control.pack(side="top", fill="x")

        self.create_tab_buttons()

        self.quiz_frame = tk.Frame(self.content_frame, bg="#e0f7fa")
        self.challenges_frame = tk.Frame(self.content_frame, bg="#e0f7fa")
        self.minigames_frame = tk.Frame(self.content_frame, bg="#e0f7fa")
        self.achievements_frame = tk.Frame(self.content_frame, bg="#e0f7fa")
        self.leaderboard_frame = tk.Frame(self.content_frame, bg="#e0f7fa")

        self.show_quiz_tab()

    def create_tab_buttons(self):
        button_style = {"font": ("Comic Sans MS", 12), "bg": "#81c784", "fg": "white", "activebackground": "#66bb6a"}
        
        tk.Button(self.tab_control, text="Quiz 🧠", command=self.show_quiz_tab, **button_style).pack(side="left", padx=5, pady=5)
        tk.Button(self.tab_control, text="Challenges 🌱", command=self.show_challenges_tab, **button_style).pack(side="left", padx=5, pady=5)
        tk.Button(self.tab_control, text="Mini-Games 🎮", command=self.show_minigames_tab, **button_style).pack(side="left", padx=5, pady=5)
        tk.Button(self.tab_control, text="Achievements 🏅", command=self.show_achievements_tab, **button_style).pack(side="left", padx=5, pady=5)
        tk.Button(self.tab_control, text="Leaderboard 🏆", command=self.show_leaderboard_tab, **button_style).pack(side="left", padx=5, pady=5)
        tk.Button(self.tab_control, text="Back", command=self.create_level_selection_page, **button_style).pack(side="right", padx=5, pady=5)

    def clear_frame(self):
        self.cancel_animation()
        for widget in self.master.winfo_children():
            widget.destroy()

    def hide_all_frames(self):
        for frame in [self.quiz_frame, self.challenges_frame, self.achievements_frame, self.minigames_frame, self.leaderboard_frame]:
            frame.pack_forget()

    # --- Quiz Section ---
    def show_quiz_tab(self):
        self.hide_all_frames()
        self.quiz_frame.pack(expand=True, fill="both")
        self.display_quiz_question()

    def display_quiz_question(self):
        for widget in self.quiz_frame.winfo_children():
            widget.destroy()

        questions_for_level = list(QUIZ_QUESTIONS[self.user_level].keys())
        available_questions = list(set(questions_for_level) - self.quiz_questions_asked)
        
        if not available_questions:
            messagebox.showinfo("Quiz Complete", "You've answered all available quiz questions!")
            self.quiz_questions_asked.clear()
            available_questions = list(questions_for_level)

        question_text = random.choice(available_questions)
        correct_answer = QUIZ_QUESTIONS[self.user_level][question_text]
        self.quiz_questions_asked.add(question_text)

        tk.Label(self.quiz_frame, text="Quiz Time! 🧠", font=("Comic Sans MS", 20, "bold"), pady=10, bg="#e0f7fa").pack()
        tk.Label(self.quiz_frame, text=question_text, font=("Comic Sans MS", 14), wraplength=700, pady=10, bg="#e0f7fa").pack()

        options = [correct_answer]
        all_answers = list(QUIZ_QUESTIONS[self.user_level].values())
        other_answers = [ans for ans in all_answers if ans != correct_answer]
        options.extend(random.sample(other_answers, min(3, len(other_answers))))
        random.shuffle(options)

        for option in options:
            btn = tk.Button(self.quiz_frame, text=option, font=("Comic Sans MS", 12), bg="#b2dfdb", fg="#004d40",
                            command=lambda ans=option: self.check_quiz_answer(ans, correct_answer))
            btn.pack(pady=5, padx=20, ipadx=10, ipady=5, fill="x")

    def check_quiz_answer(self, user_answer, correct_answer):
        if user_answer == correct_answer:
            points_earned = 10
            self.user_points += points_earned
            self.correct_quiz_answers += 1
            messagebox.showinfo("Correct! ✅", f"You earned {points_earned} points!")
        else:
            messagebox.showerror("Incorrect! ❌", f"The correct answer was: {correct_answer}")
            
        self.update_ui()
        self.check_achievements()
        self.display_quiz_question()

    # --- Challenges Section ---
    def show_challenges_tab(self):
        self.hide_all_frames()
        self.challenges_frame.pack(expand=True, fill="both")

        for widget in self.challenges_frame.winfo_children():
            widget.destroy()

        tk.Label(self.challenges_frame, text="Daily Challenges 🌱", font=("Comic Sans MS", 20, "bold"), pady=10, bg="#e0f7fa").pack()
        
        challenges_for_level = CHALLENGES[self.user_level]
        sorted_challenges = sorted(challenges_for_level.items(), key=lambda item: item[1]['points'])
        
        for challenge, data in sorted_challenges:
            challenge_frame = tk.Frame(self.challenges_frame, borderwidth=1, relief="solid", padx=10, pady=10, bg="#eafaf1")
            challenge_frame.pack(fill="x", pady=5)
            
            status = "Completed" if challenge in self.completed_challenges else "Locked"
            is_unlocked = self.user_points >= data.get('unlock_points', 0)
            
            if status == "Completed":
                tk.Label(challenge_frame, text="✅ Completed!", font=("Comic Sans MS", 12), bg="#eafaf1").pack(side="right")
            elif not is_unlocked:
                tk.Label(challenge_frame, text=f"🔒 Locked (Need {data['unlock_points']} points)", font=("Comic Sans MS", 12), bg="#eafaf1").pack(side="right")
            else:
                btn = tk.Button(challenge_frame, text="Mark as Complete", command=lambda ch=challenge, pts=data['points']: self.complete_challenge(ch, pts))
                btn.pack(side="right")

            tk.Label(challenge_frame, text=f"{challenge}", font=("Comic Sans MS", 14, "bold"), bg="#eafaf1").pack(side="top", anchor="w")
            tk.Label(challenge_frame, text=f"• {data['description']}", font=("Comic Sans MS", 10), wraplength=700, bg="#eafaf1").pack(side="top", anchor="w", padx=10)
            tk.Label(challenge_frame, text=f"+{data['points']} points", font=("Comic Sans MS", 12), fg="blue", bg="#eafaf1").pack(side="left", padx=10)
    
    def complete_challenge(self, challenge, points):
        if challenge not in self.completed_challenges:
            self.user_points += points
            self.completed_challenges.add(challenge)
            messagebox.showinfo("Challenge Complete! 🎉", f"You earned {points} points for completing the '{challenge}' challenge.")
            self.update_ui()
            self.check_achievements()
            self.show_challenges_tab()
        else:
            messagebox.showwarning("Already Completed", "You have already completed this challenge!")

    # --- Mini-Games Section ---
    def show_minigames_tab(self):
        self.hide_all_frames()
        self.minigames_frame.pack(expand=True, fill="both")

        for widget in self.minigames_frame.winfo_children():
            widget.destroy()

        tk.Label(self.minigames_frame, text="Fun Mini-Games! 🎮", font=("Comic Sans MS", 20, "bold"), pady=10, bg="#e0f7fa").pack()
        
        button_style = {"font": ("Comic Sans MS", 14), "bg": "#80cbc4", "fg": "#004d40", "activebackground": "#4db6ac"}

        for game_name in MINIGAMES[self.user_level]:
            if game_name == "Plant a Seed":
                tk.Button(self.minigames_frame, text="Plant a Seed 🌱", command=self.start_seed_sower, **button_style).pack(pady=10)
            elif game_name == "River Cleanup":
                tk.Button(self.minigames_frame, text="River Cleanup 💧", command=self.start_river_cleanup, **button_style).pack(pady=10)
            elif game_name == "Recycling Puzzle":
                tk.Button(self.minigames_frame, text="Recycling Puzzle 🧩", command=self.start_recycling_puzzle, **button_style).pack(pady=10)
            elif game_name == "Eco-Runner":
                tk.Button(self.minigames_frame, text="Eco-Runner 🏃", command=self.start_eco_runner, **button_style).pack(pady=10)

    # --- Game 1: Plant a Seed ---
    def start_seed_sower(self):
        game_window = tk.Toplevel(self.master)
        game_window.title("Plant a Seed")
        game_window.geometry("400x400")
        game_window.configure(bg="#f8bbd0")

        instruction_label = tk.Label(game_window, text="Click on the items to make the seed grow!", font=("Comic Sans MS", 12), bg="#f8bbd0")
        instruction_label.pack(pady=10)
        
        seed_label = tk.Label(game_window, text="🌱", font=("Comic Sans MS", 50), bg="#f8bbd0")
        seed_label.pack(pady=20)
        
        items_frame = tk.Frame(game_window, bg="#f8bbd0")
        items_frame.pack(pady=20)
        
        required_items_sequence = list(SEED_SOWER_DATA.keys())
        current_step = 0

        def on_click(item_name):
            nonlocal current_step
            if current_step < len(required_items_sequence) and item_name == required_items_sequence[current_step]:
                messagebox.showinfo("Great!", f"You've added the {item_name.lower()}!")
                current_step += 1
                if current_step == len(required_items_sequence):
                    self.minigame_completions.add("Plant a Seed")
                    self.user_points += 50
                    self.update_ui()
                    self.check_achievements()
                    messagebox.showinfo("Success!", "Your plant is fully grown! +50 points!")
                    game_window.destroy()
            else:
                messagebox.showerror("Oops!", "That's not the right item. Try again!")

        for item, emoji in SEED_SOWER_DATA.items():
            tk.Button(items_frame, text=emoji, font=("Comic Sans MS", 30), bg="#c8e6c9", command=lambda i=item: on_click(i)).pack(side="left", padx=10)

    # --- Game 2: River Cleanup ---
    def start_river_cleanup(self):
        points = 0
        total_time = 30
        
        game_window = tk.Toplevel(self.master)
        game_window.title("River Cleanup")
        game_window.geometry("800x600")
        game_window.configure(bg="#aed6f1")

        canvas = tk.Canvas(game_window, width=800, height=600, bg="#aed6f1", highlightthickness=0)
        canvas.pack()
        canvas.create_rectangle(0, 300, 800, 600, fill="#4fc3f7")
        
        points_label = tk.Label(game_window, text=f"Points: {points}", font=("Comic Sans MS", 16, "bold"), bg="#aed6f1")
        points_label.place(x=10, y=10)
        time_label = tk.Label(game_window, text=f"Time: {total_time}", font=("Comic Sans MS", 16), bg="#aed6f1")
        time_label.place(x=650, y=10)
        
        is_game_running = True
        
        def update_timer(t):
            nonlocal is_game_running, points
            if t > 0 and is_game_running:
                t -= 1
                time_label.config(text=f"Time: {t}")
                game_window.after(1000, lambda: update_timer(t))
            else:
                is_game_running = False
                messagebox.showinfo("Time's Up! ⌛", f"Game Over! You collected a total of {points} points!")
                self.user_points += points
                self.update_ui()
                self.check_achievements()
                game_window.destroy()

        def spawn_trash():
            if is_game_running:
                all_trash_recyclable = list(RIVER_CLEANUP_RECYCLABLE_ITEMS.items())
                all_trash_non_recyclable = list(RIVER_CLEANUP_NON_RECYCLABLE_ITEMS.items())
                
                trash_choices = all_trash_recyclable + all_trash_non_recyclable
                
                trash_type, emoji = random.choice(trash_choices)
                is_recyclable = trash_type in RIVER_CLEANUP_RECYCLABLE_ITEMS

                x = random.randint(50, 750)
                y = random.randint(350, 550)
                
                btn_color = "#4caf50" if is_recyclable else "#f44336"
                
                trash_btn = tk.Button(canvas, text=emoji, font=("Comic Sans MS", 20), bg=btn_color, fg="white")
                trash_btn.place(x=x, y=y, width=40, height=40)
                
                trash_btn.is_recyclable = is_recyclable
                trash_btn.bind("<Button-1>", lambda event: collect_trash(trash_btn))
                
                game_window.after(random.randint(500, 1500), spawn_trash)

        def collect_trash(btn):
            nonlocal points
            points_earned = 0
            if btn.is_recyclable:
                points_earned = 10
                messagebox.showinfo("Recycled! ✅", f"You recycled an item and earned +{points_earned} points!")
            else:
                points_earned = 5
                messagebox.showinfo("Removed! 🗑️", f"You removed an item and earned +{points_earned} points.")
            
            points += points_earned
            points_label.config(text=f"Points: {points}")
            btn.destroy()

        update_timer(total_time)
        spawn_trash()

    # --- Game 3: Recycling Puzzle ---
    def start_recycling_puzzle(self):
        game_window = tk.Toplevel(self.master)
        game_window.title("Recycling Puzzle")
        game_window.geometry("600x600")
        game_window.configure(bg="#e8f5e9")

        tk.Label(game_window, text="Drag the items to the correct bin!", font=("Comic Sans MS", 16, "bold"), bg="#e8f5e9").pack(pady=10)
        
        bins_frame = tk.Frame(game_window, bg="#e8f5e9")
        bins_frame.pack(pady=20)
        
        bins = {}
        for category in RECYCLING_CATEGORIES.keys():
            bin_label = tk.Label(bins_frame, text=category, font=("Comic Sans MS", 12), width=10, height=5, relief="raised", bg="#c8e6c9")
            bin_label.pack(side="left", padx=5)
            bin_label.drop_target = category
            bins[category] = bin_label

        items_frame = tk.Frame(game_window, bg="#e8f5e9")
        items_frame.pack(pady=20)
        
        items = []
        for category, item_list in RECYCLING_CATEGORIES.items():
            for item in item_list:
                items.append({'item': item, 'category': category})
        random.shuffle(items)
        
        items_to_place = []
        for item_data in items:
            item_label = tk.Label(items_frame, text=item_data['item'], font=("Comic Sans MS", 12), relief="raised", bg="#f0f4c3")
            item_label.pack(pady=5)
            item_label.drag_data = item_data
            items_to_place.append(item_label)

        def on_drag_start(event):
            widget = event.widget
            widget._drag_start_x = event.x
            widget._drag_start_y = event.y

        def on_drag_motion(event):
            widget = event.widget
            x = widget.winfo_x() + (event.x - widget._drag_start_x)
            y = widget.winfo_y() + (event.y - widget._drag_start_y)
            widget.place(x=x, y=y)
            
        def on_drag_release(event):
            widget = event.widget
            target_widget = event.widget.winfo_containing(event.x_root, event.y_root)

            if target_widget and hasattr(target_widget, 'drop_target'):
                item_category = widget.drag_data['category']
                bin_category = target_widget.drop_target
                
                if item_category == bin_category:
                    self.user_points += RECYCLING_PUZZLE_POINTS
                    self.update_ui()
                    messagebox.showinfo("Correct!", f"You correctly placed the {widget.drag_data['item']}! +{RECYCLING_PUZZLE_POINTS} points.")
                    widget.destroy()
                    
                    if not any(w.winfo_exists() for w in items_to_place):
                        self.minigame_completions.add("Recycling Puzzle")
                        self.check_achievements()
                        messagebox.showinfo("Puzzle Complete!", "You've sorted all the items!")
                        game_window.destroy()
                else:
                    messagebox.showerror("Incorrect!", f"That's not the right bin for {widget.drag_data['item']}!")
                    widget.place(x=0, y=0)
            else:
                widget.place(x=0, y=0)
        
        for item_label in items_to_place:
            item_label.bind("<Button-1>", on_drag_start)
            item_label.bind("<B1-Motion>", on_drag_motion)
            item_label.bind("<ButtonRelease-1>", on_drag_release)
            
        tk.Button(game_window, text="Back to Mini-Games", command=game_window.destroy, font=("Comic Sans MS", 12)).pack(pady=10)

    # --- Game 4: Eco-Runner (New) ---
    def start_eco_runner(self):
        game_window = tk.Toplevel(self.master)
        game_window.title("Eco-Runner")
        game_window.geometry("800x400")
        game_window.configure(bg="#8fbc8f")

        canvas = tk.Canvas(game_window, width=800, height=400, bg="#8fbc8f", highlightthickness=0)
        canvas.pack()

        player = canvas.create_text(50, 300, text="🏃", font=("Comic Sans MS", 30))
        player_y_speed = 0
        is_game_running = True
        score = 0
        
        score_label = tk.Label(game_window, text=f"Score: {score}", font=("Comic Sans MS", 16, "bold"), bg="#8fbc8f")
        score_label.place(x=10, y=10)
        
        obstacles = []
        collectibles = []
        
        def jump(event):
            nonlocal player_y_speed
            if is_game_running and canvas.coords(player)[1] >= 290:
                player_y_speed = -20

        def spawn_item():
            if not is_game_running:
                return

            item_type = random.choice(["obstacle", "collectible"])
            if item_type == "obstacle":
                emoji = random.choice(list(ECO_RUNNER_DATA["Obstacles"].values()))
                item_id = canvas.create_text(800, random.randint(280, 350), text=emoji, font=("Comic Sans MS", 30))
                obstacles.append(item_id)
            else:
                emoji = random.choice(list(ECO_RUNNER_DATA["Collectables"].values()))
                item_id = canvas.create_text(800, random.randint(200, 250), text=emoji, font=("Comic Sans MS", 30))
                collectibles.append(item_id)

            game_window.after(random.randint(1000, 2500), spawn_item)

        def game_loop():
            nonlocal player_y_speed, score, is_game_running
            if not is_game_running:
                return

            canvas.move(player, 0, player_y_speed)
            player_y_speed += 1.5
            
            if canvas.coords(player)[1] > 300:
                canvas.coords(player, canvas.coords(player)[0], 300)
                player_y_speed = 0

            for item in obstacles + collectibles:
                canvas.move(item, -10, 0)
                
            player_coords = canvas.coords(player)
            for item in list(obstacles):
                item_coords = canvas.coords(item)
                if abs(player_coords[0] - item_coords[0]) < 20 and abs(player_coords[1] - item_coords[1]) < 20:
                    score += ECO_RUNNER_DATA["Points_lost_per_obstacle"]
                    is_game_running = False
                    messagebox.showinfo("Game Over! 💥", f"You hit a polluter! Final Score: {score}")
                    self.user_points += score
                    self.update_ui()
                    self.check_achievements()
                    game_window.destroy()

            for item in list(collectibles):
                item_coords = canvas.coords(item)
                if abs(player_coords[0] - item_coords[0]) < 20 and abs(player_coords[1] - item_coords[1]) < 20:
                    score += ECO_RUNNER_DATA["Points_per_collectible"]
                    canvas.delete(item)
                    collectibles.remove(item)

            score_label.config(text=f"Score: {score}")
            game_window.after(50, game_loop)

        game_window.bind("<space>", jump)
        game_window.bind("<Up>", jump)
        
        def on_close():
            nonlocal is_game_running
            is_game_running = False
            game_window.destroy()

        game_window.protocol("WM_DELETE_WINDOW", on_close)
        
        spawn_item()
        game_loop()

    # --- Achievements Section ---
    def show_achievements_tab(self):
        self.hide_all_frames()
        self.achievements_frame.pack(expand=True, fill="both")
        
        for widget in self.achievements_frame.winfo_children():
            widget.destroy()

        tk.Label(self.achievements_frame, text="Your Badges & Ribbons 🏅", font=("Comic Sans MS", 20, "bold"), pady=10, bg="#e0f7fa").pack()

        for name, data in ACHIEVEMENTS.items():
            status = "Unlocked" if name in self.unlocked_achievements else "Locked"
            
            achievement_frame = tk.Frame(self.achievements_frame, bg="#f0f7fa")
            achievement_frame.pack(pady=5, anchor="w", padx=20)
            
            badge_icon = "🔓" if status == "Unlocked" else "🔒"
            text_color = "#4caf50" if status == "Unlocked" else "#9e9e9e"

            tk.Label(achievement_frame, text=badge_icon, font=("Comic Sans MS", 20), bg="#f0f7fa").pack(side="left")
            tk.Label(achievement_frame, text=f"{name}", font=("Comic Sans MS", 14, "bold"), fg=text_color, bg="#f0f7fa").pack(side="left", padx=10)
            tk.Label(achievement_frame, text=data['description'], font=("Comic Sans MS", 12), wraplength=500, bg="#f0f7fa").pack(side="left")
            if status == "Locked":
                tk.Label(achievement_frame, text=f"(Needs {data['points_threshold']} pts)", font=("Comic Sans MS", 10), bg="#f0f7fa", fg="red").pack(side="left", padx=5)

    def check_achievements(self):
        for name, data in ACHIEVEMENTS.items():
            if name not in self.unlocked_achievements:
                is_unlocked = False
                if data.get("points_threshold") and self.user_points >= data["points_threshold"]:
                    is_unlocked = True
                elif name == "Eco-Cadet" and self.correct_quiz_answers > 0:
                    is_unlocked = True
                elif name == "Green Thumb" and "Plant a Seed" in self.minigame_completions:
                    is_unlocked = True
                elif name == "Eco-Warrior" and len(self.completed_challenges) >= 3:
                    is_unlocked = True
                elif name == "Master of Nature" and len(self.minigame_completions) >= 3:
                    is_unlocked = True
                
                if is_unlocked:
                    self.unlocked_achievements.add(name)
                    messagebox.showinfo("Achievement Unlocked!", f"You earned the '{name}' badge: {data['description']}")
                    self.save_user_specific_data()
                    self.update_ui()

    # --- Leaderboard Section ---
    def show_leaderboard_tab(self):
        self.hide_all_frames()
        self.leaderboard_frame.pack(expand=True, fill="both")

        for widget in self.leaderboard_frame.winfo_children():
            widget.destroy()

        tk.Label(self.leaderboard_frame, text="Hall of Fame! 🏆", font=("Comic Sans MS", 20, "bold"), pady=10, bg="#e0f7fa").pack()
        
        filtered_users = {user: data for user, data in self.user_data.items() if data.get('level') == self.user_level}
        leaderboard = sorted(filtered_users.items(), key=lambda item: item[1]['points'], reverse=True)
        
        for rank, (user, data) in enumerate(leaderboard, 1):
            rank_text = f"#{rank}. {user} (Level {data['level'][-1]}) - {data['points']} Points"
            if user == self.current_user:
                label_text = f"✨ YOU! {rank_text} ✨"
                font_style = ("Comic Sans MS", 14, "bold")
                bg_color = "#fff9c4"
            else:
                label_text = rank_text
                font_style = ("Comic Sans MS", 12)
                bg_color = "#f0f4c3"
                
            tk.Label(self.leaderboard_frame, text=label_text, font=font_style, bg=bg_color, padx=10, pady=5, relief="raised").pack(pady=5, fill="x", padx=50)

    def update_ui(self):
        if self.current_user_role == "student":
            self.points_label.config(text=f"Points: {self.user_points} ✨")
            self.save_user_specific_data()
        
if __name__ == "__main__":
    root = tk.Tk()
    app = EcoQuestApp(root)
    root.mainloop()