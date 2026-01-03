"""
Review Generator Agent (Agent 2)
Generates comparative analysis and recommendations in natural language.
Uses Groq API (FREE) for LLM-powered responses with template fallbacks.
"""

from typing import Dict, Any, List, Optional
import os


class ReviewGeneratorAgent:
    """
    Agent 2: Generates comparative analysis and recommendations using LLM.
    Provides natural language responses for phone queries.
    Falls back to templates if LLM is unavailable.
    """
    
    def __init__(self):
        """Initialize the review generator agent."""
        self.use_llm = False
        self.client = None
        self.model = os.getenv("LLM_MODEL", "llama-3.1-8b-instant")
        self.llm_provider = None
        
        # Try to initialize Groq client (FREE alternative to OpenAI)
        groq_api_key = os.getenv("GROQ_API_KEY")
        openai_api_key = os.getenv("OPENAI_API_KEY")
        
        # First try Groq (FREE)
        if groq_api_key and groq_api_key != "your-groq-api-key-here":
            try:
                from groq import Groq
                self.client = Groq(api_key=groq_api_key)
                self.use_llm = True
                self.llm_provider = "groq"
                print("✓ Using Groq LLM (FREE)")
            except ImportError:
                print("Groq package not installed. Trying OpenAI...")
            except Exception as e:
                print(f"Failed to initialize Groq client: {e}")
        
        # Fallback to OpenAI if Groq not available
        if not self.use_llm and openai_api_key and openai_api_key != "your-openai-api-key-here":
            try:
                from openai import OpenAI
                self.client = OpenAI(api_key=openai_api_key)
                self.use_llm = True
                self.llm_provider = "openai"
                self.model = os.getenv("LLM_MODEL", "gpt-3.5-turbo")
                print("✓ Using OpenAI LLM")
            except ImportError:
                print("OpenAI package not installed. Using template responses.")
            except Exception as e:
                print(f"Failed to initialize OpenAI client: {e}")
        
        if not self.use_llm:
            print("ℹ️ No LLM configured. Using template responses (still works fine!).")
    
    def format_phone_for_context(self, phone: Dict) -> str:
        """Format phone data for LLM context."""
        return f"""
Model: {phone.get('model_name', 'Unknown')}
Release: {phone.get('release_date', 'N/A')}
Display: {phone.get('display', 'N/A')}
Battery: {phone.get('battery', 'N/A')} ({phone.get('battery_capacity', 'N/A')} mAh)
Camera: {phone.get('camera', 'N/A')} (Main: {phone.get('main_camera_mp', 'N/A')}MP)
RAM: {phone.get('ram', 'N/A')} ({phone.get('ram_gb', 'N/A')}GB)
Storage: {phone.get('storage', 'N/A')}
Price: ${phone.get('price', 'N/A')}
Chipset: {phone.get('chipset', 'N/A')}
        """.strip()
    
    def _call_llm(self, system_prompt: str, user_prompt: str, max_tokens: int = 200) -> Optional[str]:
        """Make LLM API call with error handling. Supports Groq and OpenAI."""
        if not self.use_llm or not self.client:
            return None
        
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt}
                ],
                max_tokens=max_tokens,
                temperature=0.7
            )
            return response.choices[0].message.content
        except Exception as e:
            print(f"LLM call failed: {e}")
            return None
    
    def generate_specs_response(self, phone: Dict) -> str:
        """Generate a natural language response for phone specs."""
        system_prompt = "You are a helpful Samsung phone advisor. Provide concise, accurate information."
        user_prompt = f"""Based on the following phone specifications, provide a brief, helpful summary:

{self.format_phone_for_context(phone)}

Provide a 2-3 sentence summary highlighting the key features. Be concise and informative."""
        
        llm_response = self._call_llm(system_prompt, user_prompt)
        if llm_response:
            return llm_response
        
        return self._template_specs_response(phone)
    
    def _template_specs_response(self, phone: Dict) -> str:
        """Template-based specs response (fallback)."""
        name = phone.get('model_name', 'This phone')
        display = phone.get('display_size', 'N/A')
        display_type = phone.get('display_type', 'display')
        battery = phone.get('battery_capacity', 'N/A')
        camera = phone.get('main_camera_mp', 'N/A')
        ram = phone.get('ram_gb', 'N/A')
        storage = phone.get('storage_gb', 'N/A')
        price = phone.get('price')
        chipset = phone.get('chipset', 'N/A')
        
        response = f"{name} features a {display} {display_type}"
        
        if battery:
            response += f", {battery}mAh battery"
        if camera:
            response += f", and {camera}MP main camera"
        
        response += "."
        
        if ram and storage:
            response += f" It comes with {ram}GB RAM and up to {storage}GB storage"
        
        if price:
            response += f", priced at ${price:.2f}"
        
        response += "."
        
        if chipset and chipset != 'N/A':
            response += f" Powered by {chipset}."
        
        return response
    
    def generate_comparison(self, phone1: Dict, phone2: Dict, focus: Optional[str] = None) -> str:
        """Generate a comparison between two phones."""
        system_prompt = "You are a helpful Samsung phone advisor providing detailed comparisons."
        user_prompt = f"""Compare these two Samsung phones:

Phone 1:
{self.format_phone_for_context(phone1)}

Phone 2:
{self.format_phone_for_context(phone2)}

{"Focus on: " + focus if focus else "Provide a general comparison."}

Provide a brief comparison highlighting key differences and recommend which is better for different use cases. Keep it under 150 words."""
        
        llm_response = self._call_llm(system_prompt, user_prompt, max_tokens=250)
        if llm_response:
            return llm_response
        
        return self._template_comparison(phone1, phone2)
    
    def _template_comparison(self, phone1: Dict, phone2: Dict) -> str:
        """Template-based comparison (fallback)."""
        p1_name = phone1.get('model_name', 'Phone 1')
        p2_name = phone2.get('model_name', 'Phone 2')
        
        comparison = f"**Comparing {p1_name} and {p2_name}:**\n\n"
        
        # Camera comparison
        cam1 = phone1.get('main_camera_mp', 0) or 0
        cam2 = phone2.get('main_camera_mp', 0) or 0
        if cam1 > cam2:
            comparison += f"📷 **Camera:** {p1_name} has a better camera ({cam1}MP vs {cam2}MP)\n"
        elif cam2 > cam1:
            comparison += f"📷 **Camera:** {p2_name} has a better camera ({cam2}MP vs {cam1}MP)\n"
        else:
            comparison += f"📷 **Camera:** Both have similar {cam1}MP cameras\n"
        
        # Battery comparison
        bat1 = phone1.get('battery_capacity', 0) or 0
        bat2 = phone2.get('battery_capacity', 0) or 0
        if bat1 > bat2:
            comparison += f"🔋 **Battery:** {p1_name} has larger battery ({bat1}mAh vs {bat2}mAh)\n"
        elif bat2 > bat1:
            comparison += f"🔋 **Battery:** {p2_name} has larger battery ({bat2}mAh vs {bat1}mAh)\n"
        else:
            comparison += f"🔋 **Battery:** Both have {bat1}mAh batteries\n"
        
        # RAM comparison
        ram1 = phone1.get('ram_gb', 0) or 0
        ram2 = phone2.get('ram_gb', 0) or 0
        if ram1 > ram2:
            comparison += f"💾 **RAM:** {p1_name} has more RAM ({ram1}GB vs {ram2}GB)\n"
        elif ram2 > ram1:
            comparison += f"💾 **RAM:** {p2_name} has more RAM ({ram2}GB vs {ram1}GB)\n"
        else:
            comparison += f"💾 **RAM:** Both have {ram1}GB RAM\n"
        
        # Price comparison
        price1 = phone1.get('price', 0) or 0
        price2 = phone2.get('price', 0) or 0
        if price1 and price2:
            if price1 < price2:
                comparison += f"💰 **Price:** {p1_name} is more affordable (${price1:.0f} vs ${price2:.0f})\n"
            elif price2 < price1:
                comparison += f"💰 **Price:** {p2_name} is more affordable (${price2:.0f} vs ${price1:.0f})\n"
            else:
                comparison += f"💰 **Price:** Both priced at ${price1:.0f}\n"
        
        # Recommendation
        comparison += "\n**Recommendation:**\n"
        if cam1 > cam2 and bat1 >= bat2:
            comparison += f"{p1_name} is recommended for photography and long usage."
        elif cam2 > cam1 and bat2 >= bat1:
            comparison += f"{p2_name} is recommended for photography and long usage."
        elif price1 < price2:
            comparison += f"{p1_name} offers better value for money."
        elif price2 < price1:
            comparison += f"{p2_name} offers better value for money."
        else:
            comparison += "Both are excellent choices depending on your priorities."
        
        return comparison
    
    def generate_recommendation(
        self,
        best_phone: Optional[Dict],
        alternatives: List[Dict],
        category: Optional[str] = None,
        max_price: Optional[float] = None
    ) -> str:
        """Generate a recommendation response."""
        if not best_phone and not alternatives:
            return "I couldn't find any phones matching your criteria. Please try different requirements."
        
        phones_context = ""
        if best_phone:
            phones_context += f"Best Match:\n{self.format_phone_for_context(best_phone)}\n\n"
        
        if alternatives:
            phones_context += "Alternatives:\n"
            for phone in alternatives[:3]:
                phones_context += f"- {phone['model_name']}: ${phone.get('price', 'N/A')}, "
                phones_context += f"{phone.get('battery_capacity', 'N/A')}mAh, "
                phones_context += f"{phone.get('main_camera_mp', 'N/A')}MP\n"
        
        system_prompt = "You are a helpful Samsung phone advisor providing recommendations."
        user_prompt = f"""Based on the following phone options, provide a recommendation:

{phones_context}

User is looking for: {category or 'general use'}
Budget: {'Under $' + str(int(max_price)) if max_price else 'No specific budget'}

Provide a concise recommendation (2-3 sentences) explaining why the best match is recommended."""
        
        llm_response = self._call_llm(system_prompt, user_prompt)
        if llm_response:
            return llm_response
        
        return self._template_recommendation(best_phone, alternatives, category, max_price)
    
    def _template_recommendation(
        self,
        phone: Optional[Dict],
        alternatives: List[Dict],
        category: Optional[str],
        max_price: Optional[float]
    ) -> str:
        """Template-based recommendation (fallback)."""
        if not phone:
            if alternatives:
                phone = alternatives[0]
            else:
                return "I couldn't find a phone matching your criteria."
        
        response = "**Recommendation:**\n\n"
        
        # Build criteria string
        criteria_parts = []
        if category:
            criteria_parts.append(f"{category}")
        if max_price:
            criteria_parts.append(f"under ${max_price:.0f}")
        
        if criteria_parts:
            response += f"Based on your requirements ({', '.join(criteria_parts)}), "
        else:
            response += "Based on overall performance, "
        
        response += f"I recommend the **{phone['model_name']}**.\n\n"
        
        # Highlight key features
        features = []
        if phone.get('battery_capacity'):
            features.append(f"{phone['battery_capacity']}mAh battery")
        if phone.get('main_camera_mp'):
            features.append(f"{phone['main_camera_mp']}MP camera")
        if phone.get('ram_gb'):
            features.append(f"{phone['ram_gb']}GB RAM")
        
        if features:
            response += f"It offers: {', '.join(features)}.\n"
        
        if phone.get('price'):
            response += f"Price: ${phone['price']:.2f}\n"
        
        # Mention alternatives
        if alternatives and len(alternatives) > 1:
            other_options = [a['model_name'] for a in alternatives[1:3] if a['model_name'] != phone['model_name']]
            if other_options:
                response += f"\nOther options to consider: {', '.join(other_options)}"
        
        return response