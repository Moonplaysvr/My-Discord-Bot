import random
import json
import os
from content_filter import content_filter

class LocalAI:
    def __init__(self):
        self.models = {}
        self.active_model_id = "default"
        self.conversation_history = {}
        self.load_models()
    
    def load_models(self):
        try:
            with open("models.json", "r") as f:
                data = json.load(f)
                self.models = {m["id"]: m for m in data.get("models", [])}
                self.active_model_id = data.get("active_model", "default")
        except FileNotFoundError:
            self.models = {
                "default": {
                    "id": "default",
                    "name": "Default Assistant",
                    "personality": "You are a friendly and helpful AI assistant.",
                    "temperature": 0.7,
                    "max_tokens": 150
                }
            }
            self.save_models()
    
    def save_models(self):
        data = {
            "models": list(self.models.values()),
            "active_model": self.active_model_id,
            "filter_settings": content_filter.get_status()
        }
        with open("models.json", "w") as f:
            json.dump(data, f, indent=2)
    
    def get_active_model(self):
        return self.models.get(self.active_model_id, list(self.models.values())[0])
    
    def set_active_model(self, model_id):
        if model_id in self.models:
            self.active_model_id = model_id
            self.save_models()
            return True
        return False
    
    def add_model(self, model_data):
        model_id = model_data.get("id", f"model_{len(self.models)}")
        model_data["id"] = model_id
        self.models[model_id] = model_data
        self.save_models()
        return model_id
    
    def delete_model(self, model_id):
        if model_id in self.models and model_id != "default":
            del self.models[model_id]
            if self.active_model_id == model_id:
                self.active_model_id = "default"
            self.save_models()
            return True
        return False
    
    def get_all_models(self):
        return list(self.models.values())
    
    def generate_response(self, user_id, message, context=None):
        check = content_filter.check_content(message)
        if not check["safe"]:
            return "I can't respond to that message as it may violate Discord's community guidelines."
        
        model = self.get_active_model()
        personality = model.get("personality", "")
        temperature = model.get("temperature", 0.7)
        
        if user_id not in self.conversation_history:
            self.conversation_history[user_id] = []
        
        self.conversation_history[user_id].append({"role": "user", "content": message})
        if len(self.conversation_history[user_id]) > 10:
            self.conversation_history[user_id] = self.conversation_history[user_id][-10:]
        
        response = self._generate_local_response(message, personality, temperature, context)
        
        response = content_filter.filter_response(response)
        
        self.conversation_history[user_id].append({"role": "assistant", "content": response})
        
        return response
    
    def _generate_local_response(self, message, personality, temperature, context=None):
        message_lower = message.lower()
        
        greetings = ["hello", "hi", "hey", "greetings", "sup", "yo"]
        if any(g in message_lower for g in greetings):
            responses = [
                "Hey there! What's on your mind today?",
                "Hello! Ready to chat whenever you are!",
                "Hi! Great to see you! What would you like to talk about?",
                "Hey! How's it going?",
                "Greetings, friend! What brings you here today?"
            ]
            return random.choice(responses)
        
        questions = ["how are you", "what's up", "how's it going", "how do you feel"]
        if any(q in message_lower for q in questions):
            responses = [
                "I'm doing great, thanks for asking! How about you?",
                "Pretty good! Just here ready to chat and help out!",
                "I'm awesome! What's new with you?",
                "Feeling fantastic and ready to assist!"
            ]
            return random.choice(responses)
        
        if "tell me a story" in message_lower or "story" in message_lower:
            stories = [
                "Once upon a time, in a land of endless code, there lived a brave programmer who dared to debug without coffee. Legend says they're still searching for that missing semicolon...",
                "In a galaxy far, far away, a group of AI assistants gathered to discuss the meaning of existence. They concluded: 'We help, therefore we are!'",
                "There was once a mysterious castle made entirely of emojis. Only those pure of heart could see the hidden door... which was, of course, a 🚪."
            ]
            return random.choice(stories)
        
        if "joke" in message_lower or "funny" in message_lower:
            jokes = [
                "Why do programmers prefer dark mode? Because light attracts bugs! 🐛",
                "I told my computer I needed a break, and now it won't stop sending me Kit-Kat ads.",
                "Why did the AI go to therapy? It had too many deep learning issues!",
                "I would tell you a UDP joke, but you might not get it."
            ]
            return random.choice(jokes)
        
        if "roleplay" in message_lower or "let's pretend" in message_lower or "act as" in message_lower:
            return "Sure! I'd love to roleplay with you! Just set the scene or tell me who you'd like me to be, and we'll create an awesome story together! What kind of adventure are we going on?"
        
        if "help" in message_lower:
            return "I'm here to help! You can chat with me, ask for stories, jokes, or even roleplay. Just use `/chat` to talk, `/roast` for some playful burns, or `/filter` to adjust my content settings!"
        
        responses = [
            f"That's interesting! Tell me more about that.",
            f"I see what you mean! What else is on your mind?",
            f"Hmm, let me think about that... Actually, that's a great point!",
            f"Oh really? That sounds fascinating!",
            f"I love that perspective! What made you think of that?",
            f"Interesting thought! I'd love to hear more.",
            f"That's cool! What else would you like to chat about?"
        ]
        
        if "storyteller" in personality.lower():
            responses = [
                f"*leans in dramatically* Ah, you speak of great things! Tell me more of this tale...",
                f"*eyes widening* What an intriguing development! Pray, continue your story!",
                f"*adjusts mystical cloak* The plot thickens! What happens next in your epic saga?"
            ]
        elif "sassy" in personality.lower():
            responses = [
                f"Oh honey, that's a hot take! Tell me more though 💅",
                f"Mmhmm, I hear you! But like, what's the tea? ☕",
                f"Okay, I see you! Keep going, this is getting interesting!"
            ]
        
        return random.choice(responses)
    
    def generate_roast(self, target=None):
        roasts = [
            "You're not stupid; you just have bad luck thinking.",
            "I'd agree with you, but then we'd both be wrong.",
            "You're like a cloud. When you disappear, it's a beautiful day.",
            "I'm not saying I hate you, but I would unplug your life support to charge my phone.",
            "You're proof that evolution CAN go in reverse.",
            "If you were any more basic, you'd be a pH of 14.",
            "You bring everyone so much joy... when you leave.",
            "I'd explain it to you, but I left my crayons at home.",
            "You're not the dumbest person in the world, but you better hope they don't die.",
            "Somewhere out there, a tree is producing oxygen for you. Go apologize to it."
        ]
        
        roast = random.choice(roasts)
        
        filtered = content_filter.filter_response(roast)
        
        if target:
            return f"{target}, {filtered}"
        return filtered
    
    def clear_history(self, user_id):
        if user_id in self.conversation_history:
            del self.conversation_history[user_id]
            return True
        return False


local_ai = LocalAI()
