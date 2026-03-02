import streamlit as st
import networkx as nx
import matplotlib.pyplot as plt

# --- 1. CORE ALGORITHMS ---

# The Machine: Gale-Shapley Algorithm
def stable_matching(students_prefs, projects_prefs):
    free_students = list(students_prefs.keys())
    project_matches = {}
    student_proposals = {student: list(prefs) for student, prefs in students_prefs.items()}

    while free_students:
        student = free_students.pop(0)
        top_choice_project = student_proposals[student].pop(0)
        
        if top_choice_project not in project_matches:
            project_matches[top_choice_project] = student
        else:
            current_match = project_matches[top_choice_project]
            project_preference_list = projects_prefs[top_choice_project]
            
            if project_preference_list.index(student) < project_preference_list.index(current_match):
                free_students.append(current_match)
                project_matches[top_choice_project] = student
            else:
                free_students.append(student)
                
    return {student: project for project, student in project_matches.items()}

# The Judge: Checking the Human's math for "Blocking Pairs"
def find_blocking_pair(human_matches, students_prefs, projects_prefs):
    # Iterate through every student and their manually assigned project
    for s1, p1 in human_matches.items():
        s1_pref_list = students_prefs[s1]
        p1_rank = s1_pref_list.index(p1)
        
        # Look at all projects the student likes MORE than their current assignment
        preferred_projects = s1_pref_list[:p1_rank]
        
        for p2 in preferred_projects:
            # Find out who p2 is currently matched with
            s2 = [s for s, p in human_matches.items() if p == p2][0]
            
            # Does p2 prefer s1 over their current match (s2)?
            p2_pref_list = projects_prefs[p2]
            if p2_pref_list.index(s1) < p2_pref_list.index(s2):
                return (s1, p2) # We found a blocking pair! Market is unstable.
    return None

# The Graph Engine
def draw_matching_graph(matches, title, color_line):
    G = nx.Graph()
    students = list(matches.keys())
    projects = list(matches.values())

    G.add_nodes_from(students, bipartite=0)
    G.add_nodes_from(projects, bipartite=1)
    
    for student, project in matches.items():
        G.add_edge(student, project)

    pos = nx.bipartite_layout(G, students)
    fig, ax = plt.subplots(figsize=(8, 4))
    
    node_colors = ['#ADD8E6' if n in students else '#FFDAB9' for n in G.nodes()]
    nx.draw(G, pos, ax=ax, with_labels=True, node_color=node_colors, 
            node_size=3000, font_size=10, font_weight="bold", 
            width=2.5, edge_color=color_line)
    plt.title(title)
    return fig

# --- 2. WEB INTERFACE & DATA ---
st.set_page_config(page_title="Beat the Market Maker", layout="wide")

st.title("🧠 Man vs. Machine: The Matching Market Challenge")
st.markdown("""
In a market without money, we can't use prices to decide who gets what. If we just guess, we create **Blocking Pairs**—two people who prefer each other over their assigned matches, causing them to break the rules and collapse the system. 
**Your goal:** Manually assign students to projects perfectly so that NO blocking pairs exist.
""")

st.divider()

# The Complex Data (Harder for humans to guess)
default_students = {
    "Aarav":  ["Project Beta", "Project Alpha", "Project Gamma", "Project Delta"],
    "Bhavya": ["Project Alpha", "Project Delta", "Project Beta", "Project Gamma"],
    "Chirag": ["Project Alpha", "Project Beta", "Project Delta", "Project Gamma"],
    "Divya":  ["Project Gamma", "Project Delta", "Project Alpha", "Project Beta"]
}

default_projects = {
    "Project Alpha": ["Chirag", "Aarav", "Bhavya", "Divya"],
    "Project Beta":  ["Bhavya", "Chirag", "Aarav", "Divya"],
    "Project Gamma": ["Divya", "Aarav", "Bhavya", "Chirag"],
    "Project Delta": ["Aarav", "Bhavya", "Divya", "Chirag"]
}

col1, col2 = st.columns(2)
with col1:
    st.subheader("🎓 Student Preferences")
    st.dataframe(default_students)
with col2:
    st.subheader("🔬 Project Preferences")
    st.dataframe(default_projects)

st.divider()

# --- 3. THE GAME: HUMAN INPUT ---
st.subheader("Step 1: The Human Attempt")
st.write("Try to build a stable economy. Assign each student to a unique project.")

hc1, hc2, hc3, hc4 = st.columns(4)
with hc1: h_aarav = st.selectbox("Aarav's Match:", ["Project Alpha", "Project Beta", "Project Gamma", "Project Delta"], index=0)
with hc2: h_bhavya = st.selectbox("Bhavya's Match:", ["Project Alpha", "Project Beta", "Project Gamma", "Project Delta"], index=1)
with hc3: h_chirag = st.selectbox("Chirag's Match:", ["Project Alpha", "Project Beta", "Project Gamma", "Project Delta"], index=2)
with hc4: h_divya = st.selectbox("Divya's Match:", ["Project Alpha", "Project Beta", "Project Gamma", "Project Delta"], index=3)

human_matches = {"Aarav": h_aarav, "Bhavya": h_bhavya, "Chirag": h_chirag, "Divya": h_divya}

# --- 4. THE JUDGMENT ---
if st.button("Test My Matches", type="secondary"):
    # Check for duplicates first
    if len(set(human_matches.values())) < 4:
        st.error("🚨 Invalid Market! You assigned multiple students to the same project. Try again.")
    else:
        blocking_pair = find_blocking_pair(human_matches, default_students, default_projects)
        
        if blocking_pair:
            st.error(f"💥 MARKET COLLAPSE! You created a Blocking Pair: **{blocking_pair[0]}** and **{blocking_pair[1]}**.")
            st.write(f"*{blocking_pair[0]} prefers {blocking_pair[1]} over their current match, AND {blocking_pair[1]} prefers {blocking_pair[0]} over their current match. They will abandon the system!*")
            fig = draw_matching_graph(human_matches, "Unstable Human Market", "#FF0000")
            st.pyplot(fig)
        else:
            st.success("🎉 Incredible! You found a perfectly stable match using human intuition!")
            fig = draw_matching_graph(human_matches, "Stable Human Market", "#4CAF50")
            st.pyplot(fig)

st.divider()

# --- 5. THE MACHINE OVERRIDE ---
st.subheader("Step 2: Let the Algorithm Solve It")
st.write("Watch the Gale-Shapley mechanism design algorithm instantly find the mathematically perfect, zero-collapse solution.")

if st.button("Run Gale-Shapley Algorithm", type="primary"):
    machine_matches = stable_matching(default_students, default_projects)
    st.success("🤖 Market Cleared by Algorithm. Zero blocking pairs detected. Strict stability achieved.")
    
    fig2 = draw_matching_graph(machine_matches, "Mathematically Stable Market (Gale-Shapley)", "#4CAF50")
    st.pyplot(fig2)