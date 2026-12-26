# TerminalQuiz
#### Video Demo:  https://youtu.be/_0Gk3IhYwPQ
#### Description:

TerminalQuiz is an interactive, adaptable quiz program that runs entirely inside the terminal. Written in Python, it uses external files only for question banks, player records, audio, and reaction GIFs. I created this for my CS50 final project because I am currently studying to become a teacher, and I wanted to build something I could actually bring into a classroom one day. By keeping the questions separate from the code, the program can easily be adapted to different subjects, grade levels, or lesson plans. I have added a set of 115 math and programming questions aimed at students up to age 16, to provide an example of what the questions could look like. I hope to keep refining it over time as a fun, engaging practice tool for my future students.

It runs in a terminal for a retro style, though it is not just plain text: it features color-coded output, interactive function graphs drawn in the terminal, a formatted leaderboard table, end-of-game GIF animations, and looping background music alongside sound effects that I made myself.

### Features

- **Flexible question engine:** Loads and shuffles questions dynamically from an external `questions.txt` file, making it straightforward to swap in new problem sets without modifying any code.
- **Three distinct question types:** Supports multiple-choice questions (with shuffled order), interactive terminal graphing questions where students write a Python function expression to match a plotted curve, and randomly generated linear algebra equations (`x + a = b` and `x - a = b`).
- **Lives and scoring system:** Players start with 3 lives and lose a life on each incorrect answer. The quiz continues until the player answers every question or runs out of lives.
- **Persistent player tracking and leaderboard:** Saves each player's username, high score, last score, and total attempts in `data.csv`, and displays either the full leaderboard or an individual player's stats using a formatted `rich` table.
- **Post-game answer key:** At the end of a run, players can look up the correct answer to any question they encountered during that session.
- **Audio and visual feedback:** Plays custom looping background music, sound effects for right and wrong answers, and a performance-based GIF rendered directly in the terminal after the quiz ends.

### Project Structure

- `quiz.py` The core Python application containing all the game logic, input validation, terminal rendering, audio playback, and file I/O. It initializes the `pygame` mixer and custom `plotext` color theme, loads `data.csv` and `questions.txt` in `load_files()`, greets new or returning players in `intro()`, and starts questions through `questions_engine()`. Dedicated handlers (`multiple_choice_question()`, `graph_question()` / `update_widget()` / `_get_widget_answer()`, and `random_question()`) manage each question format, while `draw_leaderboard()`, `binary_search()`, and the post-game loop in `main()` handle scores, lookups, and answer review.
- `questions.txt` is a plain-text, pipe-delimited (`|`) question bank. The first three lines document the expected syntax for each question type (`multiple_choice`, `random`, and `widget`) and are skipped on load. Currently has an example file containing questions that could be used in a real classroom scenario.
- `data.csv` stores persistent user statistics with the columns `Username, HighScore, LastScore, TimesPlayed`. Records are kept sorted alphabetically by username whenever the file is saved.
- `music.wav`, `correct.wav` and `incorrect.wav` are original background music and sound effects created by me and played via `pygame.mixer`.
- `great.gif`, `thumbs.gif` and `bad.gif` are reaction GIFs displayed inside the terminal at the end of a session using `plotext.gif()`, chosen based on whether the player beat their all-time high score, improved on their previous attempt, or scored lower.

### Design Choices

- **Keeping everything in the terminal:** Early on, I experimented with plotting graphs using a separate GUI widget (which is why graphing questions are still named `widget` in the code). However, switching to `plotext` and `rich` allowed colors, function plots, leaderboard tables, and GIFs to live inside one cohesive terminal window with a distinct aesthetic and without having to swap between multiple windows.
- **Pipe-delimited (`|`) question format:** I chose `|` instead of commas to separate fields in `questions.txt` because math and programming questions frequently contain commas—such as coordinates like `(0, 9)`, data sets, or Python lists that would break a standard CSV parser. Keeping three explanatory header lines at the top also makes the file self-documenting for someone adding new questions.
- **Numerical grading for graphing questions:** Instead of checking whether a student's function string matches the answer character-for-character, `update_widget()` evaluates both expressions across 201 points on `[-2, 20]` and compares the results with `numpy.allclose(..., equal_nan=True)`. This way, mathematically equivalent inputs like `2*x+5`, `5+2*x`, or `x+x+5` are all accepted. Sampling 201 points gives smooth curves on a 40-column terminal plot, `_evaluate_expression()` safely catches division by zero by returning `NaN`, and `valid_function()` restricts input characters to `x`, digits, and basic math operators before evaluation.
- **In-place terminal redraws:** For graphing questions, invalid syntax prompts and updated curve overlays use ANSI escape sequences to move the cursor back to the graph area (`plot_height + 3` rows up) and clear old error lines in place. This keeps the graph cleanly updated on screen instead of scrolling repeated prompts down the terminal.
- **Sorted CSV with binary search:** Rather than introducing a full database for a lightweight classroom tool, `data.csv` keeps user records human-readable and easy to inspect or reset. Sorting the rows alphabetically on every save allows `binary_search()` to look up returning users and leaderboard searches in `O(log n)` time.
- **Seeded random algebra questions:** Each `random` question slot is assigned a fixed random seed at startup (`random_question_seeds`). If a player types invalid non-numeric input and is re-prompted, the exact same equation is regenerated, preventing players from intentionally entering invalid input to "reroll" for an easier problem.

### How to Run

1. Make sure you have Python installed.
2. Install the required dependencies:
   ```
   pip install pillow pygame numpy plotext rich
   ```
3. Run the quiz from the project directory:
   ```
   python3 quiz.py
   ```

### Future Plans

In the future, I plan to expand the question engine with additional interactive question types, support selecting between multiple themed question files at startup, and refine further for classroom use (based on feedback and testing with real students, something I haven't done so far).
