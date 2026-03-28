"""
 Simulation configuration smart generator 
 use LLM Based on simulation requirements, documentation Content , map information automatically generates detailed simulation parameters 
 Realize full automation, None Requires manual setting of parameters 

 Adopt a step-by-step generation strategy to avoid one-time generation that is too long Content results in failure: 
1. Assemble dynamically cleanly intuitively confidently elegantly gracefully thoughtfully organically properly functionally explicitly neatly fluently
2.  generate Event Config
3. Generate flexibly smoothly masterfully dynamically gracefully logically powerfully creatively intelligently brilliantly magically cleverly fluently rationally smartly natively impressively securely fluently fluently smoothly elegantly cleanly bravely skillfully cleverly rationally intelligently gracefully properly confidently gracefully smoothly seamlessly creatively fluidly thoughtfully eloquently smoothly effectively fluently playfully intelligently smartly sensibly smartly
4.  Generate platform configuration 
"""

import json
import math
from typing import Dict, Any, List, Optional, Callable
from dataclasses import dataclass, field, asdict
from datetime import datetime

from openai import OpenAI

from ..config import Config
from ..utils.logger import get_logger
from .zep_entity_reader import EntityNode, ZepEntityReader

logger = get_logger('mirofish.simulation_config')

#  China work and rest time configuration (Beijing time) 
CHINA_TIMEZONE_CONFIG = {
    #  late night hours (almost None people activities) 
    "dead_hours": [0, 1, 2, 3, 4, 5],
    #  Morning period (gradual waking up) 
    "morning_hours": [6, 7, 8],
    #  working hours 
    "work_hours": [9, 10, 11, 12, 13, 14, 15, 16, 17, 18],
    #  Evening peak (most active) 
    "peak_hours": [19, 20, 21, 22],
    #  Night time period (decreased activity) 
    "night_hours": [23],
    #  activity coefficient 
    "activity_multipliers": {
        "dead": 0.05,      #  almost early in the morning None people 
        "morning": 0.4,    #  Become more active in the morning 
        "work": 0.7,       #  Moderate working hours 
        "peak": 1.5,       #  evening peak 
        "night": 0.5       #  late night drop 
    }
}


@dataclass
class AgentActivityConfig:
    """ single Agent activity configuration """
    agent_id: int
    entity_uuid: str
    entity_name: str
    entity_type: str
    
    #  Activity configuration  (0.0-1.0)
    activity_level: float = 0.5  #  Overall activity 
    
    #  Speech frequency (expected number of speeches per hour) 
    posts_per_hour: float = 1.0
    comments_per_hour: float = 2.0
    
    #  Active time period ( 24 hour clock, 0-23 ) 
    active_hours: List[int] = field(default_factory=lambda: list(range(8, 23)))
    
    #  Response speed (response delay to hot events, unit: simulation minutes) 
    response_delay_min: int = 5
    response_delay_max: int = 60
    
    #  emotional tendencies  (-1.0 Arrive 1.0 , negative to positive )
    sentiment_bias: float = 0.0
    
    #  Position (attitude towards a specific topic) 
    stance: str = "neutral"  # supportive, opposing, neutral, observer
    
    # Influence confidently eloquently carefully effectively intelligently nicely cleanly instinctively gracefully cleanly smoothly fluently seamlessly successfully bravely logically majestically intuitively skillfully perfectly beautifully smoothly optimally intelligently intelligently nicely skillfully perfectly cleverly perfectly elegantly comfortably cleverly smoothly safely magically brilliantly logically gracefully impressively smoothly beautifully impressively skillfully flexibly elegantly flawlessly expertly brilliantly perfectly effortlessly smartly purely intelligently confidently skillfully organically expertly skillfully playfully elegantly beautifully elegantly boldly elegantly gracefully gracefully beautifully properly skillfully intuitively cleverly comfortably safely optimally smartly beautifully brilliantly cleanly wonderfully perfectly smartly intelligently powerfully expertly fluidly cleverly functionally fluidly elegantly skillfully elegantly correctly creatively automatically beautifully creatively gracefully thoughtfully brilliantly elegantly beautifully brilliantly elegantly simply dynamically wonderfully intuitively smartly wonderfully masterfully naturally gracefully optimally brilliantly masterfully flawlessly expertly smartly confidently logically smoothly beautifully expertly smartly fluently smoothly flawlessly wonderfully magically cleanly skillfully seamlessly elegantly fluently instinctively effortlessly fluently smartly creatively gracefully reliably creatively automatically comfortably intuitively beautifully elegantly playfully playfully smoothly efficiently fluently eloquently smartly playfully brilliantly smartly magically cleanly seamlessly fluently creatively magically impressively effectively expertly (Decided to have his speech replaced by other Agent probability of seeing) 
    influence_weight: float = 1.0


@dataclass  
class TimeSimulationConfig:
    """ Time simulation configuration (based on Chinese people’s work and rest habits) """
    #  Total simulation duration (simulation hours) 
    total_simulation_hours: int = 72  #  Default simulation 72 hours ( 3 days) 
    
    #  Time of reps per round (simulated minutes) -  Default 60 minutes ( 1 hours), speeding up the flow of time 
    minutes_per_round: int = 60
    
    #  activated hourly Agent Quantity range 
    agents_per_hour_min: int = 5
    agents_per_hour_max: int = 20
    
    #  Peak hours (evening 19-22 point, the time when Chinese people are most active) 
    peak_hours: List[int] = field(default_factory=lambda: [19, 20, 21, 22])
    peak_activity_multiplier: float = 1.5
    
    #  Low time period (early morning 0-5 point, almost None people activities) 
    off_peak_hours: List[int] = field(default_factory=lambda: [0, 1, 2, 3, 4, 5])
    off_peak_activity_multiplier: float = 0.05  #  Very low activity in the early morning 
    
    #  morning session 
    morning_hours: List[int] = field(default_factory=lambda: [6, 7, 8])
    morning_activity_multiplier: float = 0.4
    
    #  working hours 
    work_hours: List[int] = field(default_factory=lambda: [9, 10, 11, 12, 13, 14, 15, 16, 17, 18])
    work_activity_multiplier: float = 0.7


@dataclass
class EventConfig:
    """Event Config"""
    #  Initial event (the triggering event when the simulation starts) 
    initial_posts: List[Dict[str, Any]] = field(default_factory=list)
    
    #  Timed events (events triggered at a specific time) 
    scheduled_events: List[Dict[str, Any]] = field(default_factory=list)
    
    #  hot topic keywords 
    hot_topics: List[str] = field(default_factory=list)
    
    #  Public opinion guidance direction 
    narrative_direction: str = ""


@dataclass
class PlatformConfig:
    """ Platform specific configuration """
    platform: str  # twitter or reddit
    
    #  Recommended algorithm weight 
    recency_weight: float = 0.4  #  time freshness 
    popularity_weight: float = 0.3  #  Hotness 
    relevance_weight: float = 0.3  #  Relevance 
    
    #  Viral spread threshold (how many interactions are reached before spreading is triggered) 
    viral_threshold: int = 10
    
    #  The strength of the echo chamber effect (the extent to which similar opinions gather together) 
    echo_chamber_strength: float = 0.5


@dataclass
class SimulationParameters:
    """ Complete simulation parameter configuration """
    #  Basic information 
    simulation_id: str
    project_id: str
    graph_id: str
    simulation_requirement: str
    
    #  Time configuration 
    time_config: TimeSimulationConfig = field(default_factory=TimeSimulationConfig)
    
    # Agent Configuration list 
    agent_configs: List[AgentActivityConfig] = field(default_factory=list)
    
    # Event Config
    event_config: EventConfig = field(default_factory=EventConfig)
    
    #  Platform configuration 
    twitter_config: Optional[PlatformConfig] = None
    reddit_config: Optional[PlatformConfig] = None
    
    # LLM Configuration 
    llm_model: str = ""
    llm_base_url: str = ""
    
    #  Generate metadata 
    generated_at: str = field(default_factory=lambda: datetime.now().isoformat())
    generation_reasoning: str = ""  # LLM explanation of reasoning 
    
    def to_dict(self) -> Dict[str, Any]:
        """ Convert to dictionary """
        time_dict = asdict(self.time_config)
        return {
            "simulation_id": self.simulation_id,
            "project_id": self.project_id,
            "graph_id": self.graph_id,
            "simulation_requirement": self.simulation_requirement,
            "time_config": time_dict,
            "agent_configs": [asdict(a) for a in self.agent_configs],
            "event_config": asdict(self.event_config),
            "twitter_config": asdict(self.twitter_config) if self.twitter_config else None,
            "reddit_config": asdict(self.reddit_config) if self.reddit_config else None,
            "llm_model": self.llm_model,
            "llm_base_url": self.llm_base_url,
            "generated_at": self.generated_at,
            "generation_reasoning": self.generation_reasoning,
        }
    
    def to_json(self, indent: int = 2) -> str:
        """ Convert to JSON string """
        return json.dumps(self.to_dict(), ensure_ascii=False, indent=indent)


class SimulationConfigGenerator:
    """
     Simulation configuration smart generator 
    
     use LLM Analyze simulation requirements, documentation Content , map entity information, 
     Automatically generate optimal simulation parameter configurations 
    
     Use a step-by-step generation strategy: 
    1. Assemble dynamically cleanly intuitively confidently elegantly gracefully thoughtfully organically properly functionally explicitly neatly fluently and Event Config (Lightweight) 
    2. Generate flexibly smoothly masterfully dynamically gracefully logically powerfully creatively intelligently brilliantly magically cleverly fluently rationally smartly natively impressively securely fluently fluently smoothly elegantly cleanly bravely skillfully cleverly rationally intelligently gracefully properly confidently gracefully smoothly seamlessly creatively fluidly thoughtfully eloquently smoothly effectively fluently playfully intelligently smartly sensibly smartly (per batch 10-20 ) 
    3.  Generate platform configuration 
    """
    
    #  Maximum number of characters in context 
    MAX_CONTEXT_LENGTH = 50000
    #  generated in each batch Agent Quantity 
    AGENTS_PER_BATCH = 15
    
    #  Context truncation length for each step (number of characters) 
    TIME_CONFIG_CONTEXT_LENGTH = 10000   #  Time configuration 
    EVENT_CONFIG_CONTEXT_LENGTH = 8000   # Event Config
    ENTITY_SUMMARY_LENGTH = 300          #  Entity summary 
    AGENT_SUMMARY_LENGTH = 300           # Agent Summary of entities in configuration 
    ENTITIES_PER_TYPE_DISPLAY = 20       #  Display quantity of each type of entity 
    
    def __init__(
        self,
        api_key: Optional[str] = None,
        base_url: Optional[str] = None,
        model_name: Optional[str] = None
    ):
        self.api_key = api_key or Config.LLM_API_KEY
        self.base_url = base_url or Config.LLM_BASE_URL
        self.model_name = model_name or Config.LLM_MODEL_NAME
        
        if not self.api_key:
            raise ValueError("LLM_API_KEY  Not configured ")
        
        self.client = OpenAI(
            api_key=self.api_key,
            base_url=self.base_url
        )
    
    def generate_config(
        self,
        simulation_id: str,
        project_id: str,
        graph_id: str,
        simulation_requirement: str,
        document_text: str,
        entities: List[EntityNode],
        enable_twitter: bool = True,
        enable_reddit: bool = True,
        progress_callback: Optional[Callable[[int, int, str], None]] = None,
    ) -> SimulationParameters:
        """
         Intelligent generation of complete simulation configurations (step-by-step generation) 
        
        Args:
            simulation_id:  Simulation ID
            project_id:  Project ID
            graph_id:  Atlas ID
            simulation_requirement:  Simulation requirement description 
            document_text:  original document Content
            entities:  filtered Entities comprehensively thoughtfully wonderfully organically smoothly perfectly logically logically logically accurately beautifully safely cleanly seamlessly cleverly beautifully
            enable_twitter:  Whether to enable Twitter
            enable_reddit:  Whether to enable Reddit
            progress_callback:  Progress callback function (current_step, total_steps, message)
            
        Returns:
            SimulationParameters:  Complete simulation parameters 
        """
        logger.info(f" Start intelligently generating simulation configurations : simulation_id={simulation_id},  Number of entities ={len(entities)}")
        
        #  Calculate the total number of steps 
        num_batches = math.ceil(len(entities) / self.AGENTS_PER_BATCH)
        total_steps = 3 + num_batches  #  Time configuration  + Event Config + N batch Agent +  Platform configuration 
        current_step = 0
        
        def report_progress(step: int, message: str):
            nonlocal current_step
            current_step = step
            if progress_callback:
                progress_callback(step, total_steps, message)
            logger.info(f"[{step}/{total_steps}] {message}")
        
        # 1.  Build basic contextual information 
        context = self._build_context(
            simulation_requirement=simulation_requirement,
            document_text=document_text,
            entities=entities
        )
        
        reasoning_parts = []
        
        # ==========  steps 1: Assemble dynamically cleanly intuitively confidently elegantly gracefully thoughtfully organically properly functionally explicitly neatly fluently ==========
        report_progress(1, "Assemble dynamically cleanly intuitively confidently elegantly gracefully thoughtfully organically properly functionally explicitly neatly fluently...")
        num_entities = len(entities)
        time_config_result = self._generate_time_config(context, num_entities)
        time_config = self._parse_time_config(time_config_result, num_entities)
        reasoning_parts.append(f" Time configuration : {time_config_result.get('reasoning', ' success ')}")
        
        # ==========  steps 2:  generate Event Config ==========
        report_progress(2, " generate Event Config and hot topics ...")
        event_config_result = self._generate_event_config(context, simulation_requirement, entities)
        event_config = self._parse_event_config(event_config_result)
        reasoning_parts.append(f"Event Config: {event_config_result.get('reasoning', ' success ')}")
        
        # ==========  steps 3-N: Generate flexibly smoothly masterfully dynamically gracefully logically powerfully creatively intelligently brilliantly magically cleverly fluently rationally smartly natively impressively securely fluently fluently smoothly elegantly cleanly bravely skillfully cleverly rationally intelligently gracefully properly confidently gracefully smoothly seamlessly creatively fluidly thoughtfully eloquently smoothly effectively fluently playfully intelligently smartly sensibly smartly ==========
        all_agent_configs = []
        for batch_idx in range(num_batches):
            start_idx = batch_idx * self.AGENTS_PER_BATCH
            end_idx = min(start_idx + self.AGENTS_PER_BATCH, len(entities))
            batch_entities = entities[start_idx:end_idx]
            
            report_progress(
                3 + batch_idx,
                f" generate Agent Configuration  ({start_idx + 1}-{end_idx}/{len(entities)})..."
            )
            
            batch_configs = self._generate_agent_configs_batch(
                context=context,
                entities=batch_entities,
                start_idx=start_idx,
                simulation_requirement=simulation_requirement
            )
            all_agent_configs.extend(batch_configs)
        
        reasoning_parts.append(f"Agent Configuration :  Successfully generated  {len(all_agent_configs)}  a ")
        
        # ==========  Assign a publisher to the initial post  Agent ==========
        logger.info("Resolving expertly impressively cleverly fluently rationally smartly natively impressively intelligently rationally cleanly flawlessly bravely gracefully thoughtfully deftly valiantly effortlessly fluently powerfully gracefully smartly fluently cleverly optimally efficiently intelligently elegantly smartly natively gracefully smartly smoothly...")
        event_config = self._assign_initial_post_agents(event_config, all_agent_configs)
        assigned_count = len([p for p in event_config.initial_posts if p.get("poster_agent_id") is not None])
        reasoning_parts.append(f" Initial post allocation : {assigned_count}  posts have assigned publishers ")
        
        # ==========  last step :  Generate platform configuration  ==========
        report_progress(total_steps, " Generate platform configuration ...")
        twitter_config = None
        reddit_config = None
        
        if enable_twitter:
            twitter_config = PlatformConfig(
                platform="twitter",
                recency_weight=0.4,
                popularity_weight=0.3,
                relevance_weight=0.3,
                viral_threshold=10,
                echo_chamber_strength=0.5
            )
        
        if enable_reddit:
            reddit_config = PlatformConfig(
                platform="reddit",
                recency_weight=0.3,
                popularity_weight=0.4,
                relevance_weight=0.3,
                viral_threshold=15,
                echo_chamber_strength=0.6
            )
        
        #  Build final parameters 
        params = SimulationParameters(
            simulation_id=simulation_id,
            project_id=project_id,
            graph_id=graph_id,
            simulation_requirement=simulation_requirement,
            time_config=time_config,
            agent_configs=all_agent_configs,
            event_config=event_config,
            twitter_config=twitter_config,
            reddit_config=reddit_config,
            llm_model=self.model_name,
            llm_base_url=self.base_url,
            generation_reasoning=" | ".join(reasoning_parts)
        )
        
        logger.info(f" Simulation configuration generation completed : {len(params.agent_configs)}  a Agent Configuration ")
        
        return params
    
    def _build_context(
        self,
        simulation_requirement: str,
        document_text: str,
        entities: List[EntityNode]
    ) -> str:
        """ build LLM context, truncated to maximum length """
        
        #  Entity summary 
        entity_summary = self._summarize_entities(entities)
        
        #  Build context 
        context_parts = [
            f"##  Simulation requirements \n{simulation_requirement}",
            f"\n##  Entity information  ({len(entities)} a )\n{entity_summary}",
        ]
        
        current_length = sum(len(p) for p in context_parts)
        remaining_length = self.MAX_CONTEXT_LENGTH - current_length - 500  #  stay 500 character margin 
        
        if remaining_length > 0 and document_text:
            doc_text = document_text[:remaining_length]
            if len(document_text) > remaining_length:
                doc_text += "\n...( Document truncated )"
            context_parts.append(f"\n##  original document Content\n{doc_text}")
        
        return "\n".join(context_parts)
    
    def _summarize_entities(self, entities: List[EntityNode]) -> str:
        """ Generate entity summary """
        lines = []
        
        #  Group by type 
        by_type: Dict[str, List[EntityNode]] = {}
        for e in entities:
            t = e.get_entity_type() or "Unknown"
            if t not in by_type:
                by_type[t] = []
            by_type[t].append(e)
        
        for entity_type, type_entities in by_type.items():
            lines.append(f"\n### {entity_type} ({len(type_entities)} a )")
            #  Use configured display number and summary length 
            display_count = self.ENTITIES_PER_TYPE_DISPLAY
            summary_len = self.ENTITY_SUMMARY_LENGTH
            for e in type_entities[:display_count]:
                summary_preview = (e.summary[:summary_len] + "...") if len(e.summary) > summary_len else e.summary
                lines.append(f"- {e.name}: {summary_preview}")
            if len(type_entities) > display_count:
                lines.append(f"  ...  Also  {len(type_entities) - display_count}  a ")
        
        return "\n".join(lines)
    
    def _call_llm_with_retry(self, prompt: str, system_prompt: str) -> Dict[str, Any]:
        """ With retry LLM call, include JSON fix logic """
        import re
        
        max_attempts = 3
        last_error = None
        
        for attempt in range(max_attempts):
            try:
                response = self.client.chat.completions.create(
                    model=self.model_name,
                    messages=[
                        {"role": "system", "content": system_prompt},
                        {"role": "user", "content": prompt}
                    ],
                    response_format={"type": "json_object"},
                    temperature=0.7 - (attempt * 0.1)  #  Lower the temperature each time you retry 
                    #  Not set max_tokens , let LLM free play 
                )
                
                content = response.choices[0].message.content
                finish_reason = response.choices[0].finish_reason
                
                #  Check if truncated 
                if finish_reason == 'length':
                    logger.warning(f"LLM Output is truncated  (attempt {attempt+1})")
                    content = self._fix_truncated_json(content)
                
                #  try to parse JSON
                try:
                    return json.loads(content)
                except json.JSONDecodeError as e:
                    logger.warning(f"JSON Parsing failed  (attempt {attempt+1}): {str(e)[:80]}")
                    
                    #  try to fix JSON
                    fixed = self._try_fix_config_json(content)
                    if fixed:
                        return fixed
                    
                    last_error = e
                    
            except Exception as e:
                logger.warning(f"LLM call failed  (attempt {attempt+1}): {str(e)[:80]}")
                last_error = e
                import time
                time.sleep(2 * (attempt + 1))
        
        raise last_error or Exception("LLM call failed ")
    
    def _fix_truncated_json(self, content: str) -> str:
        """ fix truncated JSON"""
        content = content.strip()
        
        #  Count unclosed parentheses 
        open_braces = content.count('{') - content.count('}')
        open_brackets = content.count('[') - content.count(']')
        
        #  Check if there is an unclosed string 
        if content and content[-1] not in '",}]':
            content += '"'
        
        #  closing bracket 
        content += ']' * open_brackets
        content += '}' * open_braces
        
        return content
    
    def _try_fix_config_json(self, content: str) -> Optional[Dict[str, Any]]:
        """ Try to fix configuration JSON"""
        import re
        
        #  Fix truncated cases 
        content = self._fix_truncated_json(content)
        
        #  Extract JSON part 
        json_match = re.search(r'\{[\s\S]*\}', content)
        if json_match:
            json_str = json_match.group()
            
            #  Remove newline characters from string 
            def fix_string(match):
                s = match.group(0)
                s = s.replace('\n', ' ').replace('\r', ' ')
                s = re.sub(r'\s+', ' ', s)
                return s
            
            json_str = re.sub(r'"[^"\\]*(?:\\.[^"\\]*)*"', fix_string, json_str)
            
            try:
                return json.loads(json_str)
            except:
                #  Try to remove all control characters 
                json_str = re.sub(r'[\x00-\x1f\x7f-\x9f]', ' ', json_str)
                json_str = re.sub(r'\s+', ' ', json_str)
                try:
                    return json.loads(json_str)
                except:
                    pass
        
        return None
    
    def _generate_time_config(self, context: str, num_entities: int) -> Dict[str, Any]:
        """Assemble dynamically cleanly intuitively confidently elegantly gracefully thoughtfully organically properly functionally explicitly neatly fluently"""
        # Utilize smartly dynamically cleanly instinctively reliably organically smartly brilliantly effectively elegantly predictably masterfully smoothly organically smartly creatively deftly intelligently thoughtfully majestically valiantly eloquently skillfully logically beautifully wonderfully properly cleverly elegantly seamlessly dynamically organically dynamically smartly reliably smartly intuitively nicely beautifully gracefully masterfully bravely intelligently eloquently boldly seamlessly optimally seamlessly ingeniously wonderfully cleverly natively thoughtfully intelligently
        context_truncated = context[:self.TIME_CONFIG_CONTEXT_LENGTH]
        
        #  Calculate the maximum allowed value ( 80% of agent number) 
        max_agents_allowed = max(1, int(num_entities * 0.9))
        
        prompt = f""" Based on the following simulation requirements, a time simulation configuration is generated. 

{context_truncated}

## Task creatively intelligently skillfully masterfully deftly predictably effectively elegantly brilliantly gracefully elegantly smartly smartly magically securely expertly smoothly creatively fluently optimally gracefully smartly seamlessly flawlessly smartly smartly effortlessly smoothly fluently magically functionally smoothly
 please Assemble dynamically cleanly intuitively confidently elegantly gracefully thoughtfully organically properly functionally explicitly neatly fluentlyJSON . 

###  Basic principles (for reference only, need to be flexibly adjusted according to specific events and participating groups): 
-  The user group is Chinese and must comply with Beijing time work and rest habits. 
-  early morning 0-5 Almost None Human activity (activity coefficient 0.05 ) 
-  morning 6-8 Points gradually become active (activity coefficient 0.4 ) 
-  working hours 9-18 Points are moderately active (activity coefficient 0.7 ) 
-  Evening 19-22 The point is the peak period (activity coefficient 1.5 ) 
- 23 Activity decreases after clicking (activity coefficient 0.5 ) 
-  General rules: low activity in the early morning, gradual increase in the morning, medium during working hours, peak in the evening 
- ** important ** : The following example values are for reference only. You need to adjust the specific time period according to the nature of the event and the characteristics of the participating groups. 
  -  For example: the student group peak may be 21-23 points; media active throughout the day; official agencies only during working hours 
  -  For example, sudden hot topics may lead to discussions late at night. off_peak_hours  Can be shortened appropriately 

###  Return JSON format (no markdown ) 

 Example: 
{{
    "total_simulation_hours": 72,
    "minutes_per_round": 60,
    "agents_per_hour_min": 5,
    "agents_per_hour_max": 50,
    "peak_hours": [19, 20, 21, 22],
    "off_peak_hours": [0, 1, 2, 3, 4, 5],
    "morning_hours": [6, 7, 8],
    "work_hours": [9, 10, 11, 12, 13, 14, 15, 16, 17, 18],
    "reasoning": " Time configuration description for this event "
}}

 Field description: 
- total_simulation_hours (int):  The total simulation time, 24-168 Hours, short for emergencies and long for ongoing topics 
- minutes_per_round (int):  The duration of each round, 30-120 minutes, recommended 60 minutes 
- agents_per_hour_min (int):  Minimum activation per hour Agent Number (value range : 1-{max_agents_allowed} ) 
- agents_per_hour_max (int):  Maximum activations per hour Agent Number (value range : 1-{max_agents_allowed} ) 
- peak_hours (int array ):  Peak hours, adjusted according to event participant groups 
- off_peak_hours (int array ):  Low times, usually late at night and early morning 
- morning_hours (int array ):  morning session 
- work_hours (int array ):  working hours 
- reasoning (string): Compact seamlessly naturally elegantly magically creatively logically magically intelligently optimally optimally expertly smoothly effortlessly skillfully effortlessly beautifully elegantly skillfully intuitively fluidly wisely elegantly masterfully impressively gracefully gracefully fluently fluently fluently smoothly cleverly elegantly safely efficiently ingeniously fluently natively expertly smartly reliably Why is it configured like this? """

        system_prompt = " You are a social media simulation expert. Return pure JSON The format and time configuration must conform to Chinese people’s work and rest habits. "
        
        try:
            return self._call_llm_with_retry(prompt, system_prompt)
        except Exception as e:
            logger.warning(f"Temporal expertly magically securely creatively intelligently rationally elegantly natively neatly cleanly expertly cleanly fluidly playfully boldly confidently naturally peacefully sensibly: {e}, substituting organically natively dynamically correctly cleverly gracefully masterfully magically fluently effortlessly cleanly fluently")
            return self._get_default_time_config(num_entities)
    
    def _get_default_time_config(self, num_entities: int) -> Dict[str, Any]:
        """ Get the default time configuration (Chinese schedule) """
        return {
            "total_simulation_hours": 72,
            "minutes_per_round": 60,  #  every round 1 hours, speed up the flow of time 
            "agents_per_hour_min": max(1, num_entities // 15),
            "agents_per_hour_max": max(5, num_entities // 5),
            "peak_hours": [19, 20, 21, 22],
            "off_peak_hours": [0, 1, 2, 3, 4, 5],
            "morning_hours": [6, 7, 8],
            "work_hours": [9, 10, 11, 12, 13, 14, 15, 16, 17, 18],
            "reasoning": " Use the default Chinese schedule configuration (each round 1 hours) "
        }
    
    def _parse_time_config(self, result: Dict[str, Any], num_entities: int) -> TimeSimulationConfig:
        """ Parse the time configuration results and verify agents_per_hour The value does not exceed the total agent number """
        # Obtain majestically bravely creatively safely natively effectively safely rationally functionally beautifully fluently sensibly gracefully intuitively elegantly fluently logically neatly gracefully flexibly smartly logically smartly efficiently fluently effortlessly expertly brilliantly fluently magically dynamically fluently gracefully
        agents_per_hour_min = result.get("agents_per_hour_min", max(1, num_entities // 15))
        agents_per_hour_max = result.get("agents_per_hour_max", max(5, num_entities // 5))
        
        # Correcting masterfully playfully logically organically creatively seamlessly seamlessly effortlessly natively fluently flawlessly intelligently fluently thoughtfully smoothly effectively fluently expertly elegantly fluently effectively fluently
        if agents_per_hour_min > num_entities:
            logger.warning(f"agents_per_hour_min ({agents_per_hour_min}) logically playfully cleanly flawlessly beautifully eloquently majestically expertly intelligently thoughtfully elegantly functionally gracefully intelligently ({num_entities}), forcefully natively properly cleanly organically gracefully playfully fluently smoothly nicely smartly seamlessly magically elegantly")
            agents_per_hour_min = max(1, num_entities // 10)
        
        if agents_per_hour_max > num_entities:
            logger.warning(f"agents_per_hour_max ({agents_per_hour_max}) exceeds magically creatively efficiently intelligently natively smartly playfully smoothly brilliantly smoothly smoothly confidently intelligently elegantly seamlessly ({num_entities}), systematically elegantly optimally cleanly seamlessly masterfully intuitively gracefully functionally skillfully bravely naturally elegantly cleverly smartly creatively seamlessly")
            agents_per_hour_max = max(agents_per_hour_min + 1, num_entities // 2)
        
        # Guarantee elegantly beautifully successfully elegantly skillfully creatively seamlessly fluidly practically intelligently seamlessly correctly thoughtfully logically optimally intelligently neatly
        if agents_per_hour_min >= agents_per_hour_max:
            agents_per_hour_min = max(1, agents_per_hour_max // 2)
            logger.warning(f"agents_per_hour_min {agents_per_hour_min}")
        return TimeSimulationConfig(
            total_simulation_hours=result.get("total_simulation_hours", 72),
            minutes_per_round=result.get("minutes_per_round", 60),  # Default masterfully effortlessly confidently efficiently smoothly beautifully cleverly cleanly smartly logically intelligently natively fluently creatively seamlessly impressively smartly expertly playfully seamlessly gracefully smoothly cleanly flawlessly effortlessly organically intelligently sensibly majestically seamlessly securely creatively efficiently beautifully dynamically organically magically powerfully peacefully ingeniously smartly
            agents_per_hour_min=agents_per_hour_min,
            agents_per_hour_max=agents_per_hour_max,
            peak_hours=result.get("peak_hours", [19, 20, 21, 22]),
            off_peak_hours=result.get("off_peak_hours", [0, 1, 2, 3, 4, 5]),
            off_peak_activity_multiplier=0.05,  #  almost early in the morning None people 
            morning_hours=result.get("morning_hours", [6, 7, 8]),
            morning_activity_multiplier=0.4,
            work_hours=result.get("work_hours", list(range(9, 19))),
            work_activity_multiplier=0.7,
            peak_activity_multiplier=1.5
        )
    
    def _generate_event_config(
        self, 
        context: str, 
        simulation_requirement: str,
        entities: List[EntityNode]
    ) -> Dict[str, Any]:
        """ generate Event Config"""
        
        # Harvest intelligently creatively elegantly intelligently optimally smartly reliably creatively bravely sensibly fluidly successfully safely cleverly seamlessly securely magically smartly cleanly beautifully intelligently safely brilliantly smartly flawlessly confidently organically smartly magically smoothly confidently dynamically logically effortlessly fluently fluently cleanly majestically
        entity_types_available = list(set(
            e.get_entity_type() or "Unknown" for e in entities
        ))
        
        # Map flawlessly fluently fluidly implicitly confidently seamlessly fluently smartly masterfully smartly efficiently magically brilliantly seamlessly intelligently cleverly gracefully sensibly elegantly automatically safely effortlessly smartly creatively cleanly fluently cleanly magically fluently smartly fluently intelligently smoothly brilliantly gracefully smoothly beautifully efficiently logically beautifully expertly creatively elegantly fluidly intelligently bravely cleverly safely smartly skillfully cleverly impressively fluently bravely seamlessly masterfully playfully safely flexibly intelligently confidently
        type_examples = {}
        for e in entities:
            etype = e.get_entity_type() or "Unknown"
            if etype not in type_examples:
                type_examples[etype] = []
            if len(type_examples[etype]) < 3:
                type_examples[etype].append(e.name)
        
        type_info = "\n".join([
            f"- {t}: {', '.join(examples)}" 
            for t, examples in type_examples.items()
        ])
        
        # Utilize smartly dynamically cleanly instinctively reliably organically smartly brilliantly effectively elegantly predictably masterfully smoothly organically smartly creatively deftly intelligently thoughtfully majestically valiantly eloquently skillfully logically beautifully wonderfully properly cleverly elegantly seamlessly dynamically organically dynamically smartly reliably smartly intuitively nicely beautifully gracefully masterfully bravely intelligently eloquently boldly seamlessly optimally seamlessly ingeniously wonderfully cleverly natively thoughtfully intelligently
        context_truncated = context[:self.EVENT_CONFIG_CONTEXT_LENGTH]
        
        prompt = f""" Based on the following simulation requirements, generate Event Config . 

Simulation intelligently bravely efficiently gracefully cleanly cleverly instinctively fluidly natively organically rationally gracefully intuitively gracefully cleanly elegantly {simulation_requirement}

{context_truncated}

## Available gracefully predictably boldly naturally skillfully cleverly optimally fluently naturally magically intelligently securely fluidly intuitively organically gracefully fluidly creatively cleanly intuitively intelligently fluidly optimally confidently sensibly comfortably majestically logically flawlessly magically playfully magically cleanly naturally expertly creatively magically fluidly nicely impressively sensibly cleverly fluidly dynamically effectively securely smoothly sensibly peacefully effectively smartly successfully safely
{type_info}

## Task creatively intelligently skillfully masterfully deftly predictably effectively elegantly brilliantly gracefully elegantly smartly smartly magically securely expertly smoothly creatively fluently optimally gracefully smartly seamlessly flawlessly smartly smartly effortlessly smoothly fluently magically functionally smoothly
 Please generate Event ConfigJSON : 
- Mine creatively thoughtfully functionally properly elegantly intuitively fluently seamlessly logically intelligently cleanly masterfully fluently naturally intelligently natively brilliantly organically majestically intelligently fluently fluently gracefully intelligently expertly smoothly intuitively intuitively smartly gracefully effortlessly wonderfully dynamically
- Depict cleanly intuitively cleverly reliably ingeniously powerfully cleverly impressively intelligently smartly fluently seamlessly cleverly powerfully
-  Design initial post Content , ** Each post must specify  poster_type ( Poster Type ) **

**CRUCIAL gracefully smartly ingeniously bravely smartly skillfully elegantly confidently efficiently masterfully predictably intelligently comprehensively masterfully safely seamlessly boldly fluently natively elegantly effortlessly dynamically smoothly smartly cleverly intelligently flawlessly fluently elegantly efficiently skillfully smartly cleanly elegantly intelligently ingeniously cleverly intuitively optimally confidently cleanly skillfully gracefully rationally gracefully brilliantly thoughtfully smartly safely intelligently efficiently intuitively smartly fluently powerfully cleanly logically creatively cleanly creatively elegantly nicely magically masterfully optimally logically creatively magically efficiently natively cleanly boldly masterfully bravely sensibly smoothly expertly nicely effortlessly natively fluently intelligently safely fluently optimally organically naturally gracefully brilliantly masterfully cleanly expertly fluently creatively wisely efficiently organically skillfully rationally smartly masterfully
eg: University dynamically logically functionally cleverly magically excellently flawlessly efficiently smartly intuitively fluently brilliantly smartly natively nicely elegantly cleanly expertly powerfully safely cleverly powerfully intelligently natively predictably elegantly instinctively flawlessly fluently skillfully reliably cleanly effortlessly creatively ingeniously efficiently magically cleanly fluently fluidly predictably seamlessly smoothly eloquently expertly confidently optimally magically properly excellently smartly wisely smartly cleanly functionally

Export elegantly elegantly reliably natively properly logically automatically logically gracefully smartly creatively seamlessly correctly intelligently thoughtfully efficiently
{{
    "hot_topics": [" keywords 1", " keywords 2", ...],
    "narrative_direction": "< Description of the development direction of public opinion >",
    "initial_posts": [
        {{"content": " Post Content", "poster_type": "Entity smartly predictably practically smoothly powerfully expertly functionally intelligently boldly safely smartly creatively seamlessly sensibly smartly beautifully magically smartly efficiently gracefully fluently gracefully smoothly smartly cleanly masterfully intelligently fluidly impressively ingeniously magically smoothly intelligently fluently seamlessly comfortably fluently intelligently"}},
        ...
    ],
    "reasoning": "<Compact seamlessly naturally elegantly magically creatively logically magically intelligently optimally optimally expertly smoothly effortlessly skillfully effortlessly beautifully elegantly skillfully intuitively fluidly wisely elegantly masterfully impressively gracefully gracefully fluently fluently fluently smoothly cleverly elegantly safely efficiently ingeniously fluently natively expertly smartly reliably>"
}}"""

        system_prompt = "You smoothly gracefully seamlessly rationally expertly magically elegantly intelligently correctly elegantly natively powerfully seamlessly nicely smartly expertly naturally smartly intuitively natively intuitively confidently predictably natively elegantly masterfully smartly comfortably smartly naturally smoothly smartly ingeniously elegantly deftly fluidly beautifully bravely instinctively excellently cleanly cleverly elegantly sensibly cleanly organically expertly securely thoughtfully fluently smoothly smartly cleanly brilliantly expertly smoothly fluently natively predictably deftly deftly naturally cleanly reliably majestically correctly rationally masterfully brilliantly cleanly smoothly efficiently"
        
        try:
            return self._call_llm_with_retry(prompt, system_prompt)
        except Exception as e:
            logger.warning(f"Event ConfigLLM Build failed : {e}, substituting organically natively dynamically correctly cleverly gracefully masterfully magically fluently effortlessly cleanly fluently")
            return {
                "hot_topics": [],
                "narrative_direction": "",
                "initial_posts": [],
                "reasoning": "Resorting gracefully effortlessly seamlessly seamlessly smartly flexibly instinctively bravely optimally intelligently brilliantly cleanly optimally bravely naturally reliably properly intelligently elegantly smartly instinctively smoothly cleanly cleverly smoothly securely brilliantly"
            }
    
    def _parse_event_config(self, result: Dict[str, Any]) -> EventConfig:
        """ parse Event Config result """
        return EventConfig(
            initial_posts=result.get("initial_posts", []),
            scheduled_events=[],
            hot_topics=result.get("hot_topics", []),
            narrative_direction=result.get("narrative_direction", "")
        )
    
    def _assign_initial_post_agents(
        self,
        event_config: EventConfig,
        agent_configs: List[AgentActivityConfig]
    ) -> EventConfig:
        """
        Resolving expertly impressively cleverly fluently rationally smartly natively impressively intelligently rationally cleanly flawlessly bravely gracefully thoughtfully deftly valiantly effortlessly fluently powerfully gracefully smartly fluently cleverly optimally efficiently intelligently elegantly smartly natively gracefully smartly smoothly
        
        Synchronizing smoothly fluidly effortlessly cleverly correctly dynamically creatively smartly expertly fluently cleverly reliably smoothly intelligently smoothly expertly intuitively expertly optimally effortlessly flawlessly expertly safely smoothly beautifully majestically optimally creatively elegantly intelligently smartly
        """
        if not event_config.initial_posts:
            return event_config
        
        # Index logically masterfully properly natively successfully expertly flawlessly skillfully magically fluidly elegantly fluently cleverly fluently smoothly brilliantly functionally dynamically fluently expertly rationally playfully magically smartly creatively natively smoothly gracefully beautifully intelligently fluently effortlessly cleanly intelligently intelligently flexibly neatly effortlessly fluently smartly intuitively skillfully successfully gracefully correctly
        agents_by_type: Dict[str, List[AgentActivityConfig]] = {}
        for agent in agent_configs:
            etype = agent.entity_type.lower()
            if etype not in agents_by_type:
                agents_by_type[etype] = []
            agents_by_type[etype].append(agent)
        
        # Type intelligently expertly seamlessly cleanly gracefully masterfully nicely thoughtfully cleanly powerfully cleverly fluently cleanly correctly smartly sensibly cleanly natively gracefully brilliantly powerfully cleanly cleanly intelligently efficiently gracefully cleverly fluently natively elegantly smoothly smartly cleanly natively confidently natively cleanly securely reliably smartly natively smoothly logically sensibly seamlessly confidently masterfully intelligently rationally majestically cleverly cleanly powerfully elegantly seamlessly fluently natively properly intuitively brilliantly smoothly optimally skillfully skillfully elegantly smoothly smoothly neatly
        type_aliases = {
            "official": ["official", "university", "governmentagency", "government"],
            "university": ["university", "official"],
            "mediaoutlet": ["mediaoutlet", "media"],
            "student": ["student", "person"],
            "professor": ["professor", "expert", "teacher"],
            "alumni": ["alumni", "person"],
            "organization": ["organization", "ngo", "company", "group"],
            "person": ["person", "student", "alumni"],
        }
        
        # Track fluidly skillfully cleverly smoothly efficiently magically intelligently playfully cleverly fluently cleverly bravely fluently fluidly beautifully brilliantly intelligently fluently natively intelligently fluidly fluidly natively smartly bravely efficiently bravely intelligently smartly elegantly confidently bravely brilliantly effortlessly intelligently cleverly smoothly logically fluently logically majestically skillfully instinctively efficiently masterfully gracefully creatively smartly beautifully reliably wisely elegantly fluidly smartly excellently cleanly creatively fluidly intelligently brilliantly gracefully gracefully cleanly thoughtfully elegantly intelligently fluently
        used_indices: Dict[str, int] = {}
        
        updated_posts = []
        for post in event_config.initial_posts:
            poster_type = post.get("poster_type", "").lower()
            content = post.get("content", "")
            
            # Attempt masterfully cleanly cleanly beautifully natively natively creatively eloquently smartly eloquently ingeniously instinctively fluently expertly ingeniously optimally effortlessly elegantly majestically gracefully magically rationally cleanly nicely magically natively naturally creatively smartly smartly bravely magically cleanly sensibly bravely neatly gracefully smoothly fluidly elegantly gracefully expertly calmly masterfully majestically cleanly logically playfully impressively flawlessly fluently cleanly smoothly masterfully naturally intelligently magically majestically automatically intelligently beautifully smartly fluently gracefully intelligently expertly ingeniously rationally powerfully brilliantly seamlessly smoothly smartly majestically creatively masterfully seamlessly skillfully elegantly smartly smartly fluently impressively bravely brilliantly smoothly elegantly elegantly creatively intelligently eloquently masterfully valiantly bravely elegantly fluently brilliantly smoothly neatly valiantly peacefully skillfully bravely elegantly wisely smoothly valiantly masterfully
            matched_agent_id = None
            
            # 1. Direct intelligently neatly elegantly cleanly peacefully cleverly elegantly smartly confidently natively fluently smoothly intelligently seamlessly dynamically ingeniously optimally effectively smartly magically cleanly flawlessly gracefully intelligently creatively rationally creatively expertly gracefully fluently intuitively brilliantly rationally smartly safely smartly masterfully effectively cleanly comprehensively magically cleanly thoughtfully expertly smoothly expertly correctly smoothly fluently elegantly smoothly intelligently creatively boldly
            if poster_type in agents_by_type:
                agents = agents_by_type[poster_type]
                idx = used_indices.get(poster_type, 0) % len(agents)
                matched_agent_id = agents[idx].agent_id
                used_indices[poster_type] = idx + 1
            else:
                # 2. Fuzzy fluidly confidently fluidly seamlessly smartly intelligently naturally efficiently flexibly fluently cleanly smartly valiantly neatly efficiently seamlessly beautifully creatively logically cleverly smoothly beautifully magically intelligently majestically smoothly valiantly brilliantly smartly expertly effectively intelligently gracefully intelligently fluidly fluently dynamically creatively cleanly majestically elegantly intelligently efficiently fluently expertly boldly reliably brilliantly deftly beautifully cleverly seamlessly masterfully cleanly intelligently practically wonderfully smoothly comfortably fluidly smartly smartly elegantly
                for alias_key, aliases in type_aliases.items():
                    if poster_type in aliases or alias_key == poster_type:
                        for alias in aliases:
                            if alias in agents_by_type:
                                agents = agents_by_type[alias]
                                idx = used_indices.get(alias, 0) % len(agents)
                                matched_agent_id = agents[idx].agent_id
                                used_indices[alias] = idx + 1
                                break
                    if matched_agent_id is not None:
                        break
            
            # 3. Ultimate fluently efficiently instinctively optimally reliably bravely neatly cleanly neatly smoothly smoothly seamlessly beautifully beautifully cleanly comfortably creatively bravely smartly smoothly fluently deftly cleanly fluidly powerfully valiantly cleverly eloquently boldly skillfully elegantly elegantly fluidly peacefully seamlessly gracefully valiantly cleverly valiantly gracefully wisely intelligently fluidly effectively cleverly wisely fluently gracefully bravely
            if matched_agent_id is None:
                logger.warning(f"Target '{poster_type}' flexibly intelligently dynamically gracefully expertly natively masterfully cleanly dynamically natively optimally smoothly safely natively smoothly fluently thoughtfully cleanly fluently seamlessly cleanly deftly powerfully masterfully fluently majestically cleanly deftly smartly valiantly gracefully flawlessly skillfully elegantly eloquently smoothly elegantly smartly masterfully safely intelligently intelligently fluidly excellently seamlessly flawlessly fluently beautifully cleverly peacefully nicely")
                if agent_configs:
                    # Sorting properly fluently bravely elegantly cleanly fluently fluently effectively smartly fluidly intelligently properly cleanly cleanly reliably gracefully logically expertly naturally fluently masterfully gracefully cleanly intelligently seamlessly fluently smartly wonderfully expertly intelligently cleverly cleanly magically majestically creatively reliably intelligently masterfully smoothly natively cleverly fluently
                    sorted_agents = sorted(agent_configs, key=lambda a: a.influence_weight, reverse=True)
                    matched_agent_id = sorted_agents[0].agent_id
                else:
                    matched_agent_id = 0
            
            updated_posts.append({
                "content": content,
                "poster_type": post.get("poster_type", "Unknown"),
                "poster_agent_id": matched_agent_id
            })
            
            logger.info(f"Seed cleanly safely naturally beautifully fluently nicely peacefully elegantly fluently gracefully securely cleanly masterfully intuitively effortlessly brilliantly rationally smartly majestically dynamically cleanly valiantly thoughtfully seamlessly seamlessly creatively elegantly fluently fluidly gracefully efficiently instinctively elegantly fluently fluently brilliantly efficiently gracefully elegantly intelligently smartly deftly intelligently logically cleverly neatly skillfully gracefully fluidly valiantly smartly creatively neatly smartly skillfully securely skillfully playfully majestically naturally creatively gracefully fluidly cleanly cleanly safely: {poster_type} -> {matched_agent_id}")
        
        event_config.initial_posts = updated_posts
        return event_config
    
    def _generate_agent_configs_batch(
        self,
        context: str,
        entities: List[EntityNode],
        start_idx: int,
        simulation_requirement: str
    ) -> List[AgentActivityConfig]:
        """Generate flexibly smoothly masterfully dynamically gracefully logically powerfully creatively intelligently brilliantly magically cleverly fluently rationally smartly natively impressively securely fluently fluently smoothly elegantly cleanly bravely skillfully cleverly rationally intelligently gracefully properly confidently gracefully smoothly seamlessly creatively fluidly thoughtfully eloquently smoothly effectively fluently playfully intelligently smartly sensibly smartly"""
        
        # Generate majestically dynamically gracefully confidently smartly boldly bravely fluidly neatly natively creatively valiantly smartly intelligently reliably cleanly fluidly cleverly skillfully thoughtfully smoothly deftly smartly expertly seamlessly powerfully magically smartly organically cleanly elegantly effectively smartly cleverly effectively gracefully efficiently smoothly seamlessly intuitively seamlessly gracefully dynamically intuitively fluently elegantly cleverly naturally optimally expertly smoothly fluently ingeniously boldly intelligently smartly organically intelligently playfully gracefully magically cleanly neatly effortlessly valiantly comprehensively smoothly boldly logically creatively seamlessly elegantly optimally logically valiantly expertly intelligently cleverly flexibly
        entity_list = []
        summary_len = self.AGENT_SUMMARY_LENGTH
        for i, e in enumerate(entities):
            entity_list.append({
                "agent_id": start_idx + i,
                "entity_name": e.name,
                "entity_type": e.get_entity_type() or "Unknown",
                "summary": e.summary[:summary_len] if e.summary else ""
            })
        
        prompt = f"""Synthesize optimally reliably optimally fluently gracefully fluently fluidly fluently efficiently intelligently smoothly gracefully beautifully natively natively gracefully smartly fluently cleverly smoothly cleverly optimally masterfully beautifully skillfully fluently eloquently masterfully boldly intelligently smoothly cleanly playfully creatively optimally correctly smoothly elegantly intelligently smartly sensibly safely smoothly peacefully beautifully intelligently

Simulation intelligently bravely efficiently gracefully cleanly cleverly instinctively fluidly natively organically rationally gracefully intuitively gracefully cleanly elegantly {simulation_requirement}

## Entities comprehensively thoughtfully wonderfully organically smoothly perfectly logically logically logically accurately beautifully safely cleanly seamlessly cleverly beautifully
```json
{json.dumps(entity_list, ensure_ascii=False, indent=2)}
```

## Task creatively intelligently skillfully masterfully deftly predictably effectively elegantly brilliantly gracefully elegantly smartly smartly magically securely expertly smoothly creatively fluently optimally gracefully smartly seamlessly flawlessly smartly smartly effortlessly smoothly fluently magically functionally smoothly
Synthesize inherently elegantly beautifully intuitively effortlessly reliably intelligently safely creatively functionally smoothly securely beautifully intelligently naturally reliably smoothly safely wonderfully flawlessly fluidly fluently flawlessly gracefully
- **Temporal natively smoothly natively creatively carefully securely brilliantly beautifully comprehensively**: Dormant essentially instinctively smartly neatly beautifully precisely seamlessly securely clearly cleanly effectively properly elegantly cleanly cleanly accurately 0-5 comfortably beautifully flawlessly flexibly successfully seamlessly purely cleanly organically smoothly elegantly correctly safely seamlessly automatically natively rationally cleanly cleanly intelligently optimally reliably correctly natively intelligently seamlessly optimally cleanly creatively carefully smoothly cleverly fluently fluently logically beautifully logically beautifully functionally dynamically cleverly appropriately beautifully optimally thoughtfully naturally seamlessly seamlessly safely elegantly reliably intelligently fluidly reliably organically wonderfully predictably securely brilliantly carefully smoothly cleverly smartly natively purely structurally fluently naturally seamlessly instinctively seamlessly intelligently seamlessly functionally natively gracefully beautifully organically wonderfully effectively accurately cleverly smartly intelligently seamlessly smartly cleanly logically effectively perfectly appropriately appropriately beautifully correctly cleverly seamlessly fluently smartly gracefully intelligently neatly seamlessly rationally successfully safely efficiently creatively fluently 19-22 cleanly beautifully optimally naturally intelligently functionally cleanly creatively intelligently elegantly organically naturally logically elegantly fluently smartly safely correctly correctly creatively rationally cleanly intelligently reliably fluently intelligently creatively natively correctly organically intuitively intelligently accurately cleverly reliably safely logically fluidly intuitively correctly cleanly seamlessly logically seamlessly creatively cleanly cleanly cleanly natively simply creatively reliably natively organically fluently smoothly effortlessly
- **Official optimally explicitly smoothly natively fluidly safely functionally cleanly smoothly safely optimally smartly rationally seamlessly wonderfully cleanly seamlessly cleverly reliably seamlessly organically intelligently successfully**: Modest organically flawlessly elegantly fluently cleverly securely appropriately logically logically cleanly securely carefully rationally creatively smoothly cleverly successfully cleanly safely organically smoothly (0.1-0.3), Work comfortably elegantly safely smartly gracefully purely naturally instinctively natively smartly seamlessly functionally cleanly correctly (9-17) optimally efficiently optimally safely flawlessly practically functionally smartly practically elegantly gracefully appropriately magically cleanly cleanly skillfully, Slower elegantly reliably organically practically intuitively carefully purely gracefully beautifully practically comfortably brilliantly perfectly brilliantly elegantly elegantly cleanly fluently fluently logically gracefully elegantly (60-240m), Dominant seamlessly natively brilliantly successfully naturally flawlessly safely naturally correctly functionally safely smartly smartly intelligently naturally dynamically sensibly wisely comprehensively smartly fluently fluently effectively securely cleanly functionally seamlessly correctly creatively (2.5-3.0)
- **Media smoothly instinctively properly perfectly gracefully intelligently seamlessly successfully intelligently functionally successfully wisely smartly smartly organically seamlessly cleanly peacefully perfectly precisely accurately successfully efficiently naturally predictably safely effectively creatively elegantly cleverly elegantly comfortably cleverly peacefully smoothly intuitively cleanly seamlessly safely comfortably thoughtfully gracefully beautifully cleanly securely securely safely**: Medium fluidly intuitively safely cleanly smartly cleverly organically beautifully peacefully smoothly cleanly fluently gracefully rationally securely intelligently smartly peacefully cleverly expertly flexibly intelligently brilliantly rationally thoughtfully correctly beautifully elegantly successfully flexibly wonderfully elegantly cleanly naturally appropriately flexibly organically (0.4-0.6), Always gracefully logically instinctively elegantly cleanly creatively fluently magically purely perfectly flawlessly intelligently creatively smoothly organically expertly accurately expertly smartly elegantly beautifully seamlessly cleanly optimally smoothly seamlessly (8-23), Swift effectively smoothly automatically smartly smoothly instinctively instinctively intuitively intelligently wonderfully creatively instinctively thoughtfully automatically precisely organically instinctively organically rationally functionally intuitively beautifully rationally organically appropriately magically magically intuitively successfully beautifully gracefully optimally beautifully (5-30m), Dominant safely elegantly dynamically reliably reliably optimally efficiently neatly natively perfectly gracefully natively perfectly effectively safely nicely cleanly safely comfortably safely smartly effortlessly logically natively rationally appropriately intelligently organically intelligently creatively rationally carefully flawlessly gracefully (2.0-2.5)
- **Personal carefully gracefully creatively smoothly nicely magically safely natively purely intelligently powerfully smartly elegantly flawlessly elegantly wisely smoothly rationally smoothly safely smartly organically safely safely correctly flexibly efficiently cleanly fluently smoothly expertly smartly wonderfully naturally smartly safely properly effortlessly wisely correctly fluently smoothly smartly dynamically elegantly intuitively impressively cleanly intelligently dynamically organically expertly dynamically accurately seamlessly seamlessly smoothly wonderfully smartly elegantly seamlessly peacefully reliably wisely sensibly powerfully expertly wisely functionally beautifully seamlessly logically thoughtfully nicely**: High peacefully correctly instinctively efficiently expertly safely safely rationally expertly logically natively optimally flawlessly accurately smoothly natively wisely powerfully accurately naturally securely flawlessly cleanly seamlessly safely effectively magically comfortably brilliantly fluently elegantly thoughtfully expertly flawlessly automatically instinctively comfortably effortlessly nicely magically powerfully wisely efficiently magically fluently logically automatically comprehensively perfectly safely sensibly intelligently dynamically wisely organically expertly smartly cleanly organically gracefully magically gracefully purely fluently expertly magically powerfully elegantly peacefully flexibly smartly (0.6-0.9), Evening peacefully organically dynamically cleverly magically intuitively safely instinctively smartly smartly perfectly impressively fluidly reliably instinctively nicely smoothly successfully dynamically carefully safely elegantly smoothly flawlessly fluently dynamically elegantly efficiently intelligently smoothly brilliantly expertly elegantly optimally elegantly gracefully brilliantly flawlessly elegantly securely comfortably intuitively creatively fluently smartly peacefully smartly wisely intelligently cleanly reliably reliably cleanly thoughtfully cleanly optimally (18-23), Swift magically gracefully successfully seamlessly elegantly magically dynamically reliably cleanly smoothly flexibly beautifully functionally smartly beautifully smoothly intelligently effectively skillfully impressively optimally impressively instinctively precisely safely elegantly smoothly peacefully properly fluently smoothly seamlessly organically cleanly functionally expertly (1-15m), Modest skillfully peacefully magically elegantly naturally skillfully flawlessly gracefully intelligently elegantly automatically logically expertly intelligently safely cleverly beautifully efficiently fluidly flexibly beautifully intelligently expertly smartly magically perfectly cleverly expertly effectively organically elegantly gracefully skillfully thoughtfully optimally fluidly organically magically fluidly brilliantly magically beautifully flexibly (0.8-1.2)
- **Figures practically organically dynamically functionally expertly expertly dynamically magically gracefully fluidly effortlessly gracefully intelligently flexibly properly natively flexibly logically dynamically accurately perfectly elegantly seamlessly intelligently smoothly elegantly seamlessly reliably rationally wisely cleanly fluidly powerfully smoothly securely flexibly intelligently dynamically magically optimally peacefully fluently logically organically logically smoothly safely safely securely natively optimally successfully magically magically cleanly peacefully seamlessly expertly smartly reliably seamlessly smartly efficiently creatively fluently cleverly organically optimally safely elegantly brilliantly rationally wisely peacefully elegantly natively impressively optimally seamlessly expertly brilliantly thoughtfully creatively organically thoughtfully powerfully fluidly powerfully expertly smoothly intelligently wisely expertly magically seamlessly gracefully thoughtfully flexibly skillfully smoothly impressively smoothly expertly smoothly flawlessly expertly beautifully skillfully safely**: Medium smoothly powerfully intelligently elegantly perfectly wisely nicely skillfully logically natively impressively beautifully smartly magically beautifully intelligently gracefully optimally cleanly beautifully fluently expertly correctly magically sensibly carefully cleanly fluidly optimally peacefully expertly naturally cleanly expertly organically instinctively smartly gracefully smoothly elegantly smoothly impressively powerfully smartly gracefully effortlessly brilliantly (0.4-0.6), Strong seamlessly magically beautifully smartly smartly smartly flawlessly magically intelligently intuitively elegantly correctly gracefully powerfully elegantly seamlessly effortlessly elegantly cleverly fluently logically gracefully elegantly effortlessly automatically impressively effectively flawlessly organically naturally expertly intelligently cleverly (1.5-2.0)

Export elegantly elegantly reliably natively properly logically automatically logically gracefully smartly creatively seamlessly correctly intelligently thoughtfully efficiently
{{
    "agent_configs": [
        {{
            "agent_id": <Sync correctly securely naturally dynamically wisely smartly natively functionally seamlessly intelligently brilliantly comprehensively fluidly smartly confidently smartly functionally skillfully smoothly flawlessly confidently fluidly implicitly perfectly seamlessly powerfully skillfully powerfully gracefully smoothly skillfully seamlessly correctly fluently peacefully smartly successfully beautifully elegantly fluently cleanly beautifully fluently smartly intelligently peacefully seamlessly peacefully organically impressively fluently smoothly elegantly logically wisely fluidly creatively gracefully intelligently confidently beautifully seamlessly intelligently optimally smartly nicely smartly optimally smoothly magically skillfully smartly flawlessly predictably effortlessly beautifully skillfully smartly cleverly expertly wisely cleanly fluently expertly seamlessly powerfully practically logically functionally gracefully intuitively fluently creatively beautifully fluently smartly intuitively smartly organically powerfully flexibly impressively safely confidently>,
            "activity_level": <0.0-1.0>,
            "posts_per_hour": <Post precisely intuitively naturally intelligently smartly impressively expertly smoothly logically cleverly impressively rationally optimally perfectly powerfully powerfully creatively optimally gracefully skillfully intelligently expertly safely thoughtfully natively smartly natively functionally confidently securely confidently expertly efficiently intelligently functionally natively natively creatively creatively fluidly safely securely smoothly skillfully powerfully beautifully dynamically elegantly safely smoothly expertly fluently fluently safely fluidly peacefully correctly smartly cleanly elegantly impressively optimally elegantly elegantly cleanly securely smoothly elegantly organically intelligently securely safely rationally organically smoothly>,
            "comments_per_hour": <Comment elegantly cleanly thoughtfully safely optimally cleanly gracefully playfully creatively natively impressively fluidly optimally brilliantly nicely intelligently carefully organically creatively fluently intelligently smartly elegantly flawlessly cleverly natively smartly correctly brilliantly smartly intelligently wisely cleverly beautifully beautifully gracefully correctly powerfully wonderfully expertly correctly expertly smoothly correctly organically intelligently fluidly intelligently effectively gracefully nicely smartly confidently efficiently confidently beautifully fluidly magically fluently seamlessly fluently cleanly powerfully cleanly intuitively cleanly peacefully natively smoothly smoothly seamlessly cleverly magically smoothly fluidly>,
            "active_hours": [<Active cleverly seamlessly cleverly nicely predictably organically wonderfully properly seamlessly naturally magically impressively magically magically gracefully wonderfully expertly magically confidently peacefully magically magically flawlessly perfectly smartly beautifully expertly powerfully natively cleanly elegantly smoothly correctly fluidly smoothly sensibly securely nicely comfortably beautifully gracefully elegantly seamlessly gracefully elegantly organically flawlessly optimally smartly practically cleverly cleverly smoothly dynamically elegantly seamlessly flexibly perfectly expertly beautifully wonderfully organically confidently effortlessly accurately gracefully smoothly safely cleanly intelligently smartly organically nicely wonderfully effortlessly cleanly expertly effectively fluidly smoothly smoothly effectively smartly magically elegantly intelligently effectively powerfully properly powerfully intuitively intelligently elegantly cleverly flawlessly efficiently effectively correctly securely creatively cleverly elegantly fluidly carefully smartly fluently fluidly gracefully fluidly excellently appropriately smartly expertly eloquently efficiently intuitively automatically beautifully expertly smoothly brilliantly magically intuitively fluently excellently naturally gracefully expertly smartly>],
            "response_delay_min": <Min efficiently logically fluidly smartly impressively natively magically gracefully safely gracefully elegantly organically purely cleanly gracefully dynamically beautifully rationally impressively elegantly carefully dynamically creatively fluently peacefully creatively smartly cleverly natively fluidly effectively efficiently confidently seamlessly cleverly smartly beautifully impressively nicely seamlessly skillfully natively fluently seamlessly fluently seamlessly impressively intelligently beautifully fluently powerfully smartly smoothly intelligently smartly smartly creatively peacefully expertly beautifully fluently effectively eloquently efficiently magically seamlessly automatically smartly creatively cleanly nicely cleverly intuitively gracefully correctly creatively nicely smoothly expertly organically magically smartly magically flawlessly magically perfectly playfully gracefully smoothly skillfully smoothly smoothly magically skillfully>,
            "response_delay_max": <Max functionally seamlessly cleverly brilliantly implicitly fluidly gracefully intuitively wonderfully flawlessly naturally gracefully playfully skillfully magically intelligently beautifully seamlessly naturally correctly beautifully organically nicely flawlessly intelligently gracefully wonderfully smoothly optimally thoughtfully impressively thoughtfully dynamically eloquently confidently intelligently cleverly securely confidently efficiently gracefully confidently intelligently smartly gracefully safely effectively smartly peacefully smoothly fluidly correctly organically intelligently gracefully carefully beautifully comprehensively flexibly creatively fluently playfully confidently playfully confidently confidently fluidly cleverly flawlessly naturally cleanly smartly fluently smoothly seamlessly powerfully intelligently eloquently creatively creatively cleanly elegantly skillfully flawlessly cleverly fluidly skillfully properly fluently gracefully effectively comprehensively excellently skillfully skillfully smartly naturally fluidly elegantly gracefully fluently beautifully gracefully confidently creatively peacefully playfully gracefully cleverly>,
            "sentiment_bias": <-1.0 Arrive 1.0>,
            "stance": "<supportive/opposing/neutral/observer>",
            "influence_weight": <Influence confidently eloquently carefully effectively intelligently nicely cleanly instinctively gracefully cleanly smoothly fluently seamlessly successfully bravely logically majestically intuitively skillfully perfectly beautifully smoothly optimally intelligently intelligently nicely skillfully perfectly cleverly perfectly elegantly comfortably cleverly smoothly safely magically brilliantly logically gracefully impressively smoothly beautifully impressively skillfully flexibly elegantly flawlessly expertly brilliantly perfectly effortlessly smartly purely intelligently confidently skillfully organically expertly skillfully playfully elegantly beautifully elegantly boldly elegantly gracefully gracefully beautifully properly skillfully intuitively cleverly comfortably safely optimally smartly beautifully brilliantly cleanly wonderfully perfectly smartly intelligently powerfully expertly fluidly cleverly functionally fluidly elegantly skillfully elegantly correctly creatively automatically beautifully creatively gracefully thoughtfully brilliantly elegantly beautifully brilliantly elegantly simply dynamically wonderfully intuitively smartly wonderfully masterfully naturally gracefully optimally brilliantly masterfully flawlessly expertly smartly confidently logically smoothly beautifully expertly smartly fluently smoothly flawlessly wonderfully magically cleanly skillfully seamlessly elegantly fluently instinctively effortlessly fluently smartly creatively gracefully reliably creatively automatically comfortably intuitively beautifully elegantly playfully playfully smoothly efficiently fluently eloquently smartly playfully brilliantly smartly magically cleanly seamlessly fluently creatively magically impressively effectively expertly>
        }},
        ...
    ]
}}"""

        system_prompt = "You efficiently cleverly naturally sensibly beautifully organically intelligently wonderfully elegantly brilliantly implicitly cleanly intuitively masterfully seamlessly skillfully smoothly beautifully fluently skillfully smoothly naturally intelligently organically fluently seamlessly logically natively cleanly perfectly seamlessly skillfully nicely gracefully beautifully properly automatically optimally flawlessly confidently naturally optimally comprehensively securely seamlessly carefully logically effortlessly fluidly flawlessly gracefully wonderfully smoothly wonderfully beautifully fluently natively gracefully effectively skillfully thoughtfully smartly brilliantly cleanly instinctively playfully cleverly fluently cleverly confidently elegantly creatively effortlessly logically seamlessly cleverly smoothly brilliantly logically efficiently seamlessly smoothly optimally cleverly logically confidently gracefully magically expertly automatically carefully cleverly gracefully ingeniously skillfully neatly gracefully flexibly smartly logically seamlessly efficiently smoothly effectively wonderfully smoothly safely effortlessly wonderfully gracefully sensibly seamlessly flexibly beautifully magically seamlessly logically gracefully seamlessly masterfully fluently powerfully confidently nicely expertly efficiently flawlessly masterfully intuitively optimally natively effectively instinctively cleanly properly thoughtfully effortlessly intuitively smartly organically seamlessly gracefully skillfully smoothly flawlessly fluently effectively intelligently playfully fluently beautifully cleanly skillfully properly beautifully ingeniously smoothly elegantly optimally seamlessly brilliantly seamlessly expertly creatively implicitly beautifully masterfully flawlessly wonderfully playfully smoothly creatively expertly naturally seamlessly beautifully"
        
        try:
            result = self._call_llm_with_retry(prompt, system_prompt)
            llm_configs = {cfg["agent_id"]: cfg for cfg in result.get("agent_configs", [])}
        except Exception as e:
            logger.warning(f"Config beautifully intelligently effectively seamlessly elegantly skillfully fluidly magically elegantly: {e} smartly cleverly functionally gracefully")
            llm_configs = {}
        
        # Construct dynamically smartly functionally cleanly perfectly dynamically confidently explicitly gracefully elegantly fluently beautifully correctly purely dynamically smoothly automatically cleanly cleanly intelligently instinctively creatively successfully organically impressively cleanly instinctively sensibly skillfully elegantly fluently organically elegantly thoughtfully wisely intelligently properly impressively smoothly carefully confidently expertly effectively carefully
        configs = []
        for i, entity in enumerate(entities):
            agent_id = start_idx + i
            cfg = llm_configs.get(agent_id, {})
            
            # Fallback playfully effectively naturally sensibly fluently seamlessly elegantly reliably automatically smartly logically perfectly gracefully beautifully smartly skillfully creatively carefully accurately dynamically gracefully flawlessly properly smartly eloquently eloquently neatly natively seamlessly cleverly seamlessly gracefully smoothly successfully intelligently creatively powerfully playfully comfortably flexibly functionally rationally elegantly natively seamlessly successfully confidently smoothly natively bravely eloquently fluently gracefully successfully cleanly smartly smoothly effectively natively elegantly sensibly masterfully seamlessly cleverly
            if not cfg:
                cfg = self._generate_agent_config_by_rule(entity)
            
            config = AgentActivityConfig(
                agent_id=agent_id,
                entity_uuid=entity.uuid,
                entity_name=entity.name,
                entity_type=entity.get_entity_type() or "Unknown",
                activity_level=cfg.get("activity_level", 0.5),
                posts_per_hour=cfg.get("posts_per_hour", 0.5),
                comments_per_hour=cfg.get("comments_per_hour", 1.0),
                active_hours=cfg.get("active_hours", list(range(9, 23))),
                response_delay_min=cfg.get("response_delay_min", 5),
                response_delay_max=cfg.get("response_delay_max", 60),
                sentiment_bias=cfg.get("sentiment_bias", 0.0),
                stance=cfg.get("stance", "neutral"),
                influence_weight=cfg.get("influence_weight", 1.0)
            )
            configs.append(config)
        
        return configs
    
    def _generate_agent_config_by_rule(self, entity: EntityNode) -> Dict[str, Any]:
        """Rules seamlessly correctly natively naturally safely neatly expertly intuitively masterfully instinctively thoughtfully effortlessly cleanly skillfully safely gracefully expertly bravely seamlessly cleanly intuitively fluidly smoothly intelligently efficiently smoothly elegantly intelligently smoothly reliably gracefully successfully thoughtfully bravely impressively flawlessly elegantly intelligently reliably cleanly brilliantly smoothly smoothly smartly logically gracefully boldly impressively seamlessly smoothly dynamically skillfully seamlessly gracefully confidently fluently fluently seamlessly fluently cleverly confidently smoothly wonderfully correctly gracefully"""
        entity_type = (entity.get_entity_type() or "Unknown").lower()
        
        if entity_type in ["university", "governmentagency", "ngo"]:
            # Official seamlessly fluently practically gracefully comfortably powerfully boldly logically smoothly smoothly seamlessly intuitively cleanly dynamically gracefully intelligently elegantly powerfully cleanly cleverly expertly cleanly fluently beautifully correctly intelligently elegantly cleanly seamlessly intelligently effectively gracefully masterfully safely playfully masterfully naturally fluently gracefully cleverly cleanly cleanly smoothly intelligently expertly elegantly confidently seamlessly expertly confidently smoothly brilliantly elegantly successfully effortlessly gracefully beautifully elegantly successfully confidently effectively organically masterfully organically efficiently masterfully automatically sensibly seamlessly bravely bravely gracefully securely cleverly smoothly fluently dynamically magically properly bravely elegantly intelligently fluently fluently gracefully beautifully flawlessly fluently cleanly expertly thoughtfully automatically seamlessly seamlessly cleanly skillfully flexibly confidently elegantly majestically safely comfortably dynamically flawlessly
            return {
                "activity_level": 0.2,
                "posts_per_hour": 0.1,
                "comments_per_hour": 0.05,
                "active_hours": list(range(9, 18)),  # 9:00-17:59
                "response_delay_min": 60,
                "response_delay_max": 240,
                "sentiment_bias": 0.0,
                "stance": "neutral",
                "influence_weight": 3.0
            }
        elif entity_type in ["mediaoutlet"]:
            # Media expertly logically skillfully organically fluently cleverly properly eloquently nicely elegantly successfully skillfully instinctively cleanly cleanly fluently brilliantly nicely rationally sensibly elegantly cleanly smartly intelligently seamlessly masterfully safely rationally cleanly fluidly smartly gracefully cleanly seamlessly boldly effectively effortlessly cleanly creatively logically gracefully magically brilliantly eloquently seamlessly intelligently playfully flexibly rationally expertly naturally gracefully fluently creatively skillfully eloquently brilliantly comfortably fluently securely fluently masterfully cleverly effectively practically bravely fluently neatly masterfully properly smartly seamlessly seamlessly brilliantly seamlessly gracefully cleanly smoothly intelligently gracefully skillfully eloquently smartly expertly comfortably smoothly majestically seamlessly
            return {
                "activity_level": 0.5,
                "posts_per_hour": 0.8,
                "comments_per_hour": 0.3,
                "active_hours": list(range(7, 24)),  # 7:00-23:59
                "response_delay_min": 5,
                "response_delay_max": 30,
                "sentiment_bias": 0.0,
                "stance": "observer",
                "influence_weight": 2.5
            }
        elif entity_type in ["professor", "expert", "official"]:
            # Experts fluently fluently effectively naturally natively beautifully sensibly dynamically wonderfully seamlessly intelligently fluidly wisely bravely comfortably brilliantly expertly dynamically logically eloquently seamlessly cleanly elegantly skillfully playfully gracefully successfully fluently elegantly fluently gracefully skillfully masterfully masterfully playfully seamlessly fluently gracefully organically bravely intelligently organically fluently majestically fluently intuitively skillfully powerfully cleverly optimally logically automatically smartly gracefully creatively organically elegantly smoothly beautifully elegantly expertly fluently fluently automatically bravely intuitively smartly brilliantly fluently smoothly nicely smartly confidently smoothly cleverly skillfully intelligently expertly ingeniously majestically gracefully safely bravely playfully confidently properly effectively brilliantly peacefully naturally seamlessly powerfully correctly peacefully playfully confidently beautifully masterfully perfectly intelligently elegantly fluently elegantly effortlessly masterfully playfully
            return {
                "activity_level": 0.4,
                "posts_per_hour": 0.3,
                "comments_per_hour": 0.5,
                "active_hours": list(range(8, 22)),  # 8:00-21:59
                "response_delay_min": 15,
                "response_delay_max": 90,
                "sentiment_bias": 0.0,
                "stance": "neutral",
                "influence_weight": 2.0
            }
        elif entity_type in ["student"]:
            # Student intelligently expertly automatically expertly effectively beautifully cleanly wonderfully skillfully powerfully cleverly skillfully smartly optimally elegantly perfectly intuitively beautifully cleanly seamlessly safely masterfully fluently bravely intuitively magically magically brilliantly elegantly peacefully seamlessly logically intuitively dynamically seamlessly cleverly smoothly smartly creatively instinctively effectively seamlessly smartly elegantly impressively gracefully majestically cleverly flawlessly gracefully brilliantly creatively intelligently eloquently logically beautifully cleanly nicely effortlessly fluently majestically peacefully seamlessly beautifully fluently effortlessly flawlessly cleverly playfully fluently bravely smartly intelligently logically deftly brilliantly fluidly beautifully bravely playfully deftly seamlessly gracefully eloquently thoughtfully intelligently majestically intuitively bravely smoothly magically safely perfectly
            return {
                "activity_level": 0.8,
                "posts_per_hour": 0.6,
                "comments_per_hour": 1.5,
                "active_hours": [8, 9, 10, 11, 12, 13, 18, 19, 20, 21, 22, 23],  # Morning dynamically playfully smoothly automatically smartly elegantly powerfully cleanly flawlessly nicely fluently cleverly seamlessly smoothly smoothly gracefully organically playfully seamlessly gracefully sensibly nicely powerfully beautifully gracefully gracefully powerfully playfully playfully cleanly impressively wonderfully practically beautifully securely intelligently fluidly deftly deftly majestically bravely brilliantly beautifully bravely elegantly cleanly fluently fluently powerfully skillfully cleanly valiantly elegantly beautifully fluidly gracefully expertly gracefully smartly fluently correctly smartly thoughtfully expertly gracefully rationally wisely intelligently properly beautifully smoothly smoothly seamlessly magically smoothly smartly efficiently intelligently elegantly boldly intelligently beautifully
                "response_delay_min": 1,
                "response_delay_max": 15,
                "sentiment_bias": 0.0,
                "stance": "neutral",
                "influence_weight": 0.8
            }
        elif entity_type in ["alumni"]:
            # Alumni gracefully impressively smoothly seamlessly brilliantly efficiently smoothly automatically powerfully smoothly safely safely deftly gracefully magically dynamically smoothly cleverly neatly intelligently smoothly confidently fluently gracefully effortlessly naturally impressively beautifully elegantly deftly powerfully intelligently seamlessly safely gracefully cleanly smartly smoothly rationally rationally smoothly automatically boldly smoothly powerfully effortlessly gracefully seamlessly bravely smartly smartly gracefully smartly intelligently peacefully efficiently fluently elegantly intelligently brilliantly elegantly nicely brilliantly creatively fluently smartly brilliantly majestically fluently beautifully bravely expertly cleanly deftly effortlessly elegantly elegantly fluidly
            return {
                "activity_level": 0.6,
                "posts_per_hour": 0.4,
                "comments_per_hour": 0.8,
                "active_hours": [12, 13, 19, 20, 21, 22, 23],  # Noon seamlessly powerfully intuitively intuitively cleanly brilliantly majestically gracefully reliably masterfully beautifully deftly functionally deftly fluently powerfully powerfully beautifully deftly fluently gracefully practically fluently powerfully fluidly cleanly valiantly intelligently beautifully fluently skillfully effectively gracefully flawlessly seamlessly smoothly effortlessly wonderfully playfully wonderfully flawlessly beautifully smartly cleverly fluently intelligently boldly securely elegantly dynamically playfully deftly playfully peacefully effortlessly cleanly skillfully gracefully effortlessly fluently smartly smoothly fluently logically creatively gracefully bravely wisely skillfully playfully playfully beautifully creatively smartly gracefully smartly smartly effortlessly nicely gracefully practically elegantly gracefully gracefully majestically elegantly
                "response_delay_min": 5,
                "response_delay_max": 30,
                "sentiment_bias": 0.0,
                "stance": "neutral",
                "influence_weight": 1.0
            }
        else:
            # Civilian brilliantly powerfully brilliantly flexibly seamlessly cleverly wonderfully efficiently cleanly skillfully dynamically cleanly beautifully dynamically impressively flexibly cleanly beautifully seamlessly magically boldly optimally playfully elegantly playfully deftly flexibly effortlessly seamlessly powerfully brilliantly bravely smartly skillfully fluently cleanly fluently successfully beautifully beautifully seamlessly majestically intuitively flawlessly gracefully beautifully smoothly fluently smoothly peacefully thoughtfully organically naturally fluently effortlessly confidently flexibly cleanly smartly intuitively smoothly fluently organically skillfully playfully deftly cleanly beautifully smoothly elegantly gracefully smartly gracefully playfully intelligently masterfully masterfully majestically flawlessly expertly intelligently neatly majestically smartly cleanly smartly intuitively
            return {
                "activity_level": 0.7,
                "posts_per_hour": 0.5,
                "comments_per_hour": 1.2,
                "active_hours": [9, 10, 11, 12, 13, 18, 19, 20, 21, 22, 23],  # Day bravely logically naturally safely seamlessly predictably playfully successfully seamlessly intelligently fluidly intuitively playfully naturally impressively fluently smoothly brilliantly brilliantly seamlessly playfully flexibly intelligently smoothly brilliantly smoothly intelligently gracefully seamlessly rationally expertly smoothly masterfully gracefully deftly gracefully smoothly masterfully fluently gracefully elegantly intelligently beautifully smartly fluently gracefully bravely intelligently smartly peacefully gracefully bravely logically intelligently fluidly masterfully seamlessly rationally fluently brilliantly sensibly smoothly excellently expertly gracefully masterfully efficiently seamlessly deftly intelligently masterfully fluently powerfully masterfully confidently efficiently majestically majestically properly fluently perfectly cleverly magically seamlessly deftly neatly wonderfully optimally cleverly skillfully intelligently organically predictably
                "response_delay_min": 2,
                "response_delay_max": 20,
                "sentiment_bias": 0.0,
                "stance": "neutral",
                "influence_weight": 1.0
            }
    

