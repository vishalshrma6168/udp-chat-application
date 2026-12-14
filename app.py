import socket
from datetime import datetime

import streamlit as st

st.set_page_config(page_title="UDP Chat", page_icon=":material/forum:", layout="centered")

st.session_state.setdefault("messages", [])
st.session_state.setdefault("udp_socket", None)
st.session_state.setdefault("connected_to", None) 

with st.sidebar:
    st.title(" :material/forum: UDP chat")
    st.caption("A lightweight group chat over UDP")
    st.text_input("Your name", key="nickname", value="Guest")
    st.text_input("Server address", key="server_host", value="127.0.0.1")
    st.number_input("Server port", min_value=1, max_value=65535, key="server_port", value=9999)
    st.caption("Start `server.py` in a terminal before connecting.")

    if st.button("Disconnect", icon=":material/link_off:", width="stretch"):
        if st.session_state.udp_socket:
            st.session_state.udp_socket.close()
        st.session_state.udp_socket = None
        st.session_state.connected_to = None
        st.rerun()

st.title("Chat room")
st.caption("Messages are sent to everyone connected to this UDP server.")


def get_socket():
    endpoint = (st.session_state.server_host.strip(), int(st.session_state.server_port))
    if st.session_state.udp_socket is None or st.session_state.connected_to != endpoint:
        if st.session_state.udp_socket:
            st.session_state.udp_socket.close()
        client = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        client.settimeout(0.05)
        st.session_state.udp_socket = client
        st.session_state.connected_to = endpoint
    return st.session_state.udp_socket


def receive_messages():
    client = st.session_state.udp_socket
    if client is None:
        return
    while True:
        try:
            payload, _ = client.recvfrom(4096)
        except (socket.timeout, BlockingIOError):
            break
        except OSError:
            break
        st.session_state.messages.append({"role": "assistant", "content": payload.decode(errors="replace"), "time": datetime.now().strftime("%H:%M")})


@st.fragment(run_every="1s")
def conversation():
    receive_messages()
    if not st.session_state.messages:
        with st.container(border=True):
            st.markdown("### Start the conversation")
            st.caption("Send a message below. Other chat clients connected to this server will receive it.")
    else:
        for message in st.session_state.messages[-100:]:
            with st.chat_message(message["role"]):
                st.write(message["content"])
                st.caption(message["time"])

    prompt = st.chat_input("Write a message…")
    if prompt:
        nickname = st.session_state.nickname.strip() or "Guest"
        outgoing = f"{nickname}: {prompt.strip()}"
        try:
            get_socket().sendto(outgoing.encode(), st.session_state.connected_to)
            st.session_state.messages.append({"role": "user", "content": prompt.strip(), "time": datetime.now().strftime("%H:%M")})
            st.rerun()
        except OSError as error:
            st.error(f"Could not send message: {error}")


conversation()
