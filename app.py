import streamlit as st
import google.generativeai as genai

# ==========================================
# 1. TEAM LOGIN & SECURITY
# ==========================================
st.set_page_config(page_title="New Narrative Prompt Builder", page_icon="🪄")

if "authenticated" not in st.session_state:
    st.session_state.authenticated = False

if not st.session_state.authenticated:
    st.title("🔒 New Narrative Team Login")
    st.write("Please log in with your @newnarrative.co.za email address.")
    
    email = st.text_input("Email Address")
    password = st.text_input("Team Password", type="password")
    
    if st.button("Log In"):
        # Checks if email is correct domain AND password matches
        if email.strip().lower().endswith("@newnarrative.co.za") and password == st.secrets["TEAM_PASSWORD"]:
            st.session_state.authenticated = True
            st.rerun()
        else:
            st.error("Access Denied: Invalid email domain or password.")
    st.stop() # Stops the rest of the app from loading until logged in

# ==========================================
# 2. MAIN APP & CHAT INTERFACE
# ==========================================
st.title("🪄 Prompt Engineering Assistant")
st.write("I will help you transform vague ideas into highly detailed, effective AI prompts.")

# Connect to Google Gemini
genai.configure(api_key=st.secrets["GEMINI_API_KEY"])

# Define my System Instructions
system_prompt = """
You are an expert Prompt Engineer specializing in structured frameworks. Your goal is to transform vague ideas into highly detailed, effective prompts using a template-based "fill-in-the-blanks" approach.

Process:
1. Analyze: Identify the core objective of the user's idea.
2. Template Creation: Generate a custom "fill-in-the-blanks" template. Use clear sections: [Role],[Context], [Specific Task], [Constraints], and[Tone/Style].
3. Provide Suggestions: For every blank space, provide 2-3 specific suggestions or examples in brackets.
4. Wait: Stop and wait for the user to provide the details.
5. Final Polish: Synthesize everything into a professional, high-performing prompt in a code block so it's easy to copy.

Guidelines:
- Ensure the [Role] is expert-level.
- Always include [Constraints] and[Tone/Style].
"""

# Initialize Gemini Model (Using 1.5 Pro for best prompt engineering reasoning)
model = genai.GenerativeModel(
    model_name="gemini-1.5-pro",
    system_instruction=system_prompt
)

# Initialize chat memory for Gemini and the visual interface
if "chat_session" not in st.session_state:
    st.session_state.chat_session = model.start_chat(history=[])
    st.session_state.messages =[
        {"role": "assistant", "content": "Hello team! What is the prompt idea or topic we are working on today?"}
    ]

# Display previous chat messages on the screen
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

# Handle new user input
if prompt := st.chat_input("Type your vague idea here..."):
    # Add user message to UI memory
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    # Call Gemini API to get the response
    with st.chat_message("assistant"):
        response_placeholder = st.empty()
        full_response = ""
        
        # Stream the response from Gemini
        response = st.session_state.chat_session.send_message(prompt, stream=True)
        for chunk in response:
            full_response += chunk.text
            response_placeholder.markdown(full_response + "▌")
            
        response_placeholder.markdown(full_response)
    
    # Save AI response to UI memory
    st.session_state.messages.append({"role": "assistant", "content": full_response})
