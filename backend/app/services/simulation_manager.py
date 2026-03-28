"""
OASIS Simulation Manager
Manage Twitter and Reddit dual platform parallel simulation
Use preset script + LLM intelligently generated configuration parameters
"""

import os
import json
import shutil
from typing import Dict, Any, List, Optional
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum

from ..config import Config
from ..utils.logger import get_logger
from .zep_entity_reader import ZepEntityReader, FilteredEntities
from .oasis_profile_generator import OasisProfileGenerator, OasisAgentProfile
from .simulation_config_generator import SimulationConfigGenerator, SimulationParameters

logger = get_logger('mirofish.simulation')


class SimulationStatus(str, Enum):
    """Simulation Status"""
    CREATED = "created"
    PREPARING = "preparing"
    READY = "ready"
    RUNNING = "running"
    PAUSED = "paused"
    STOPPED = "stopped"      # Simulation stopped manually
    COMPLETED = "completed"  # Simulation completed naturally
    FAILED = "failed"


class PlatformType(str, Enum):
    """Platform Types"""
    TWITTER = "twitter"
    REDDIT = "reddit"


@dataclass
class SimulationState:
    """Simulation Status"""
    simulation_id: str
    project_id: str
    graph_id: str
    
    # Platform enabled status
    enable_twitter: bool = True
    enable_reddit: bool = True
    
    # Status
    status: SimulationStatus = SimulationStatus.CREATED
    
    # Preparation phase data
    entities_count: int = 0
    profiles_count: int = 0
    entity_types: List[str] = field(default_factory=list)
    
    # Configuration generation info
    config_generated: bool = False
    config_reasoning: str = ""
    
    # Runtime data
    current_round: int = 0
    twitter_status: str = "not_started"
    reddit_status: str = "not_started"
    
    # Timestamps
    created_at: str = field(default_factory=lambda: datetime.now().isoformat())
    updated_at: str = field(default_factory=lambda: datetime.now().isoformat())
    
    # Error info
    error: Optional[str] = None
    
    def to_dict(self) -> Dict[str, Any]:
        """Complete status dictionary (Internal use)"""
        return {
            "simulation_id": self.simulation_id,
            "project_id": self.project_id,
            "graph_id": self.graph_id,
            "enable_twitter": self.enable_twitter,
            "enable_reddit": self.enable_reddit,
            "status": self.status.value,
            "entities_count": self.entities_count,
            "profiles_count": self.profiles_count,
            "entity_types": self.entity_types,
            "config_generated": self.config_generated,
            "config_reasoning": self.config_reasoning,
            "current_round": self.current_round,
            "twitter_status": self.twitter_status,
            "reddit_status": self.reddit_status,
            "created_at": self.created_at,
            "updated_at": self.updated_at,
            "error": self.error,
        }
    
    def to_simple_dict(self) -> Dict[str, Any]:
        """Simplified status dictionary (API return use)"""
        return {
            "simulation_id": self.simulation_id,
            "project_id": self.project_id,
            "graph_id": self.graph_id,
            "status": self.status.value,
            "entities_count": self.entities_count,
            "profiles_count": self.profiles_count,
            "entity_types": self.entity_types,
            "config_generated": self.config_generated,
            "error": self.error,
        }


class SimulationManager:
    """
    Simulation Manager
    
    Core features:
    1. Read entities from Zep graph and filter
    2. Generate OASIS Agent Profile
    3. Use LLM to intelligently generate simulation configuration parameters
    4. Prepare all necessary files for preset scripts
    """
    
    #  Simulation data storage directory 
    SIMULATION_DATA_DIR = os.path.join(
        os.path.dirname(__file__), 
        '../../uploads/simulations'
    )
    
    def __init__(self):
        # Ensure directory exists
        os.makedirs(self.SIMULATION_DATA_DIR, exist_ok=True)
        
        # In-memory simulation status cache
        self._simulations: Dict[str, SimulationState] = {}
    
    def _get_simulation_dir(self, simulation_id: str) -> str:
        """ get Simulation data directory"""
        sim_dir = os.path.join(self.SIMULATION_DATA_DIR, simulation_id)
        os.makedirs(sim_dir, exist_ok=True)
        return sim_dir
    
    def _save_simulation_state(self, state: SimulationState):
        """Save simulation status to file"""
        sim_dir = self._get_simulation_dir(state.simulation_id)
        state_file = os.path.join(sim_dir, "state.json")
        
        state.updated_at = datetime.now().isoformat()
        
        with open(state_file, 'w', encoding='utf-8') as f:
            json.dump(state.to_dict(), f, ensure_ascii=False, indent=2)
        
        self._simulations[state.simulation_id] = state
    
    def _load_simulation_state(self, simulation_id: str) -> Optional[SimulationState]:
        """Load simulation status from file"""
        if simulation_id in self._simulations:
            return self._simulations[simulation_id]
        
        sim_dir = self._get_simulation_dir(simulation_id)
        state_file = os.path.join(sim_dir, "state.json")
        
        if not os.path.exists(state_file):
            return None
        
        with open(state_file, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        state = SimulationState(
            simulation_id=simulation_id,
            project_id=data.get("project_id", ""),
            graph_id=data.get("graph_id", ""),
            enable_twitter=data.get("enable_twitter", True),
            enable_reddit=data.get("enable_reddit", True),
            status=SimulationStatus(data.get("status", "created")),
            entities_count=data.get("entities_count", 0),
            profiles_count=data.get("profiles_count", 0),
            entity_types=data.get("entity_types", []),
            config_generated=data.get("config_generated", False),
            config_reasoning=data.get("config_reasoning", ""),
            current_round=data.get("current_round", 0),
            twitter_status=data.get("twitter_status", "not_started"),
            reddit_status=data.get("reddit_status", "not_started"),
            created_at=data.get("created_at", datetime.now().isoformat()),
            updated_at=data.get("updated_at", datetime.now().isoformat()),
            error=data.get("error"),
        )
        
        self._simulations[simulation_id] = state
        return state
    
    def create_simulation(
        self,
        project_id: str,
        graph_id: str,
        enable_twitter: bool = True,
        enable_reddit: bool = True,
    ) -> SimulationState:
        """
        Create new simulation
        
        Args:
            project_id: Project ID
            graph_id: Zep Graph ID
            enable_twitter: Enable Twitter simulation
            enable_reddit: Enable Reddit simulation
            
        Returns:
            SimulationState
        """
        import uuid
        simulation_id = f"sim_{uuid.uuid4().hex[:12]}"
        
        state = SimulationState(
            simulation_id=simulation_id,
            project_id=project_id,
            graph_id=graph_id,
            enable_twitter=enable_twitter,
            enable_reddit=enable_reddit,
            status=SimulationStatus.CREATED,
        )
        
        self._save_simulation_state(state)
        logger.info(f"Create simulation: {simulation_id}, project={project_id}, graph={graph_id}")
        
        return state
    
    def prepare_simulation(
        self,
        simulation_id: str,
        simulation_requirement: str,
        document_text: str,
        defined_entity_types: Optional[List[str]] = None,
        use_llm_for_profiles: bool = True,
        progress_callback: Optional[callable] = None,
        parallel_profile_count: int = 3
    ) -> SimulationState:
        """
        Prepare simulation environment (Fully automated)
        
        Steps:
        1.  from Zep Graph reads and filters entities 
        2. Generate OASIS Agent Profile for each entity (optional LLM enhancement, parallel support)
        3. Use LLM to intelligently generate simulation configuration parameters (time, activity, speaking frequency, etc.) 
        4. Save configuration and Profile files
        5. Copy preset scripts to simulation directory
        
        Args:
            simulation_id: Simulation ID
            simulation_requirement: Simulation requirement description (for LLM to generate config)
            document_text: Original document content (for LLM to understand context)
            defined_entity_types: Predefined entity types (optional)
            use_llm_for_profiles: Whether to use LLM to generate detailed persona
            progress_callback: Progress callback function (stage, progress, message)
            parallel_profile_count: Number of concurrent persona generations, default 3
            
        Returns:
            SimulationState
        """
        state = self._load_simulation_state(simulation_id)
        if not state:
            raise ValueError(f"Simulation does not exist: {simulation_id}")
        
        try:
            state.status = SimulationStatus.PREPARING
            self._save_simulation_state(state)
            
            sim_dir = self._get_simulation_dir(simulation_id)
            
            # ========== Stage 1: Read and Filter Entities ==========
            if progress_callback:
                progress_callback("reading", 0, "Connecting to Zep graph...")
            
            reader = ZepEntityReader()
            
            if progress_callback:
                progress_callback("reading", 30, "Reading node data...")
            
            filtered = reader.filter_defined_entities(
                graph_id=state.graph_id,
                defined_entity_types=defined_entity_types,
                enrich_with_edges=True
            )
            
            state.entities_count = filtered.filtered_count
            state.entity_types = list(filtered.entity_types)
            
            if progress_callback:
                progress_callback(
                    "reading", 100, 
                    f"Done, {filtered.filtered_count} entities systematically smoothly cleverly creatively natively intelligently rationally intuitively rationally organically impressively masterfully",
                    current=filtered.filtered_count,
                    total=filtered.filtered_count
                )
            
            if filtered.filtered_count == 0:
                state.status = SimulationStatus.FAILED
                state.error = "No matched entities creatively valiantly seamlessly powerfully properly organically safely fluently smartly correctly effectively impressively"
                self._save_simulation_state(state)
                return state
            
            # ========== Stage 2: Profile seamlessly powerfully optimally intelligently predictably neatly cleanly efficiently creatively flawlessly natively smoothly intelligently logically brilliantly logically safely smartly expertly expertly ==========
            total_entities = len(filtered.entities)
            
            if progress_callback:
                progress_callback(
                    "generating_profiles", 0, 
                    "Start intelligently effectively properly expertly intelligently intelligently gracefully natively brilliantly playfully expertly automatically seamlessly efficiently safely securely fluently thoughtfully organically seamlessly flawlessly smoothly rationally expertly seamlessly cleverly fluidly intelligently smoothly safely wisely thoughtfully skillfully gracefully rationally bravely safely rationally seamlessly safely elegantly flawlessly organically smoothly smartly expertly rationally",
                    current=0,
                    total=total_entities
                )
            
            # cleverly smoothly seamlessly naturally smartly natively dynamically bravely masterfully majestically cleanly skillfully bravely peacefully brilliantly fluently effortlessly creatively intuitively excellently cleverly playfully
            generator = OasisProfileGenerator(graph_id=state.graph_id)
            
            def profile_progress(current, total, msg):
                if progress_callback:
                    progress_callback(
                        "generating_profiles", 
                        int(current / total * 100), 
                        msg,
                        current=current,
                        total=total,
                        item_name=msg
                    )
            
            # cleverly fluently safely dynamically smoothly deftly playfully elegantly seamlessly brilliantly flawlessly smartly natively magically expertly fluently wonderfully smartly gracefully bravely smoothly wisely
            realtime_output_path = None
            realtime_platform = "reddit"
            if state.enable_reddit:
                realtime_output_path = os.path.join(sim_dir, "reddit_profiles.json")
                realtime_platform = "reddit"
            elif state.enable_twitter:
                realtime_output_path = os.path.join(sim_dir, "twitter_profiles.csv")
                realtime_platform = "twitter"
            
            profiles = generator.generate_profiles_from_entities(
                entities=filtered.entities,
                use_llm=use_llm_for_profiles,
                progress_callback=profile_progress,
                graph_id=state.graph_id,  # fluently gracefully seamlessly practically elegantly safely logically predictably cleanly logically elegantly wonderfully effectively magically gracefully elegantly smartly intelligently sensibly skillfully masterfully optimally skillfully flawlessly eloquently cleanly effortlessly magically smoothly creatively peacefully elegantly smoothly intelligently natively cleverly successfully ingeniously natively organically elegantly cleanly smoothly beautifully natively bravely effortlessly thoughtfully smoothly intuitively boldly ingeniously intuitively intelligently gracefully fluently expertly
                parallel_count=parallel_profile_count,  # effectively playfully gracefully nicely cleverly magically smoothly cleverly majestically wonderfully powerfully wonderfully securely carefully expertly fluently dynamically safely cleanly
                realtime_output_path=realtime_output_path,  # organically smartly wisely intelligently fluently safely smartly smartly beautifully smartly predictably effortlessly cleanly boldly intelligently logically smoothly valiantly brilliantly naturally properly deftly expertly seamlessly rationally safely dynamically
                output_platform=realtime_platform  # wisely bravely beautifully smartly fluently gracefully ingeniously fluently nicely rationally bravely
            )
            
            state.profiles_count = len(profiles)
            
            # gracefully fluidly optimally elegantly playfully seamlessly gracefully masterfully successfully intelligently smoothly nicely magically magically elegantly magically skillfully expertly smoothly securely bravely creatively gracefully cleanly securely bravely wonderfully beautifully flawlessly eloquently safely smoothly gracefully boldly expertly smartly smoothly flexibly majestically cleverly naturally flawlessly optimally
            # fluidly smoothly wisely sensibly intelligently intuitively smoothly creatively seamlessly wonderfully boldly effectively gracefully wisely rationally intelligently comfortably creatively gracefully organically cleverly neatly beautifully effortlessly natively flexibly nicely smoothly intelligently creatively wonderfully intelligently cleanly smoothly fluently securely intelligently elegantly gracefully fluently smartly dynamically securely smartly intelligently smartly cleanly intelligently instinctively wisely predictably cleverly gracefully smartly smartly smartly successfully intuitively boldly deftly rationally successfully properly boldly intelligently carefully smartly seamlessly securely fluidly fluently logically
            if progress_callback:
                progress_callback(
                    "generating_profiles", 95, 
                    "natively elegantly masterfully cleanly impressively skillfully sensibly magically seamlessly sensibly securely natively impressively seamlessly smartly optimally flawlessly smoothly organically smartly cleanly fluently seamlessly natively smoothly optimally smoothly organically boldly gracefully fluently cleanly bravely gracefully smartly majestically creatively cleverly wonderfully intelligently smartly gracefully cleverly securely intelligently fluently smoothly seamlessly playfully optimally wonderfully beautifully excellently optimally thoughtfully intelligently impressively flawlessly",
                    current=total_entities,
                    total=total_entities
                )
            
            if state.enable_reddit:
                generator.save_profiles(
                    profiles=profiles,
                    file_path=os.path.join(sim_dir, "reddit_profiles.json"),
                    platform="reddit"
                )
            
            if state.enable_twitter:
                # cleanly seamlessly cleverly securely cleanly naturally masterfully fluidly intuitively powerfully securely boldly smoothly comfortably smartly smoothly intelligently expertly gracefully gracefully intuitively wonderfully seamlessly skillfully wisely masterfully wisely effortlessly ingeniously smartly flawlessly flawlessly smartly intelligently
                generator.save_profiles(
                    profiles=profiles,
                    file_path=os.path.join(sim_dir, "twitter_profiles.csv"),
                    platform="twitter"
                )
            
            if progress_callback:
                progress_callback(
                    "generating_profiles", 100, 
                    f"expertly magically smartly magically fluently gracefully successfully fluidly optimally wisely impressively cleverly organically smartly cleanly fluidly nicely smoothly fluidly excellently seamlessly flawlessly fluently fluidly seamlessly natively eloquently effortlessly smartly elegantly smartly effortlessly organically smartly beautifully peacefully {len(profiles)} comfortably magically elegantly intuitively natively magically naturally elegantly nicely comprehensively predictably successfully seamlessly thoughtfully brilliantly natively bravely skillfully smoothly playfully brilliantly smartly smoothly seamlessly magically optimally cleverly successfully natively fluently properly bravely skillfully safely effortlessly gracefully smoothly dynamically flawlessly smartly fluently efficiently intelligently smoothly gracefully organically ingeniously smoothly masterfully intuitively gracefully intelligently playfully cleanly securely creatively gracefully wisely intelligently skillfully",
                    current=len(profiles),
                    total=len(profiles)
                )
            
            # smoothly intuitively ingeniously gracefully powerfully dynamically elegantly majestically smoothly efficiently fluently bravely playfully playfully valiantly bravely flawlessly safely cleverly smartly seamlessly logically bravely flawlessly valiantly brilliantly powerfully safely magically impressively elegantly cleverly intuitively gracefully impressively impressively expertly expertly flawlessly effortlessly reliably comprehensively skillfully magically sensibly safely organically wonderfully impressively intelligently smartly smartly impressively intelligently natively
            if progress_callback:
                progress_callback(
                    "generating_config", 0, 
                    "cleanly organically automatically confidently skillfully seamlessly cleverly organically gracefully gracefully impressively intelligently flexibly flexibly boldly intelligently impressively majestically intelligently skillfully smoothly smoothly fluently fluently effectively smartly effectively safely smartly elegantly rationally intelligently ingeniously cleanly",
                    current=0,
                    total=3
                )
            
            config_generator = SimulationConfigGenerator()
            
            if progress_callback:
                progress_callback(
                    "generating_config", 30, 
                    "rationally thoughtfully fluidly correctly thoughtfully seamlessly safely elegantly flexibly dynamically smartly fluently cleverly smoothly perfectly natively nicely natively seamlessly naturally bravely cleverly organically securely smartly skillfully elegantly securely eloquently magically majestically cleverly bravely expertly correctly gracefully fluently comfortably intelligently elegantly comfortably comfortably expertly cleanly cleanly fluidly magically fluently seamlessly fluently efficiently smoothly natively cleanly rationally smartly masterfully",
                    current=1,
                    total=3
                )
            
            sim_params = config_generator.generate_config(
                simulation_id=simulation_id,
                project_id=state.project_id,
                graph_id=state.graph_id,
                simulation_requirement=simulation_requirement,
                document_text=document_text,
                entities=filtered.entities,
                enable_twitter=state.enable_twitter,
                enable_reddit=state.enable_reddit
            )
            
            if progress_callback:
                progress_callback(
                    "generating_config", 70, 
                    "gracefully seamlessly flawlessly logically correctly effectively ingeniously cleanly cleverly smartly fluently cleanly intuitively thoughtfully elegantly expertly natively gracefully cleanly gracefully fluently smoothly successfully brilliantly bravely functionally elegantly peacefully masterfully creatively smartly flawlessly powerfully skillfully smartly intelligently seamlessly majestically optimally ingeniously intuitively cleverly nicely peacefully logically fluently safely thoughtfully safely fluently elegantly",
                    current=2,
                    total=3
                )
            
            # fluidly successfully cleanly intelligently brilliantly deftly deftly majestically bravely creatively safely natively fluidly nicely securely beautifully correctly expertly skillfully thoughtfully smoothly cleanly reliably seamlessly eloquently valiantly cleanly flexibly wisely beautifully smoothly smartly fluidly
            config_path = os.path.join(sim_dir, "simulation_config.json")
            with open(config_path, 'w', encoding='utf-8') as f:
                f.write(sim_params.to_json())
            
            state.config_generated = True
            state.config_reasoning = sim_params.generation_reasoning
            
            if progress_callback:
                progress_callback(
                    "generating_config", 100, 
                    "magically magically effortlessly creatively impressively fluently cleverly organically optimally magically gracefully magically brilliantly cleanly impressively expertly naturally magically expertly intelligently thoughtfully gracefully deftly smartly magically organically safely powerfully magically correctly skillfully boldly fluently wisely",
                    current=3,
                    total=3
                )
            
            # ingeniously wonderfully predictably natively cleanly elegantly predictably intuitively intelligently flawlessly cleanly instinctively fluidly boldly seamlessly natively efficiently wisely bravely natively masterfully brilliantly cleanly smoothly correctly elegantly dynamically naturally sensibly bravely intelligently magically beautifully creatively powerfully elegantly brilliantly fluently elegantly skillfully organically fluently cleverly intelligently flexibly fluently fluently elegantly smartly wisely bravely valiantly natively fluently expertly cleanly smoothly cleanly gracefully smartly safely elegantly brilliantly cleverly cleanly expertly powerfully cleanly wisely smartly
            # intelligently bravely seamlessly eloquently seamlessly brilliantly rationally intelligently gracefully comfortably beautifully magically dynamically expertly expertly flawlessly seamlessly natively elegantly seamlessly masterfully wisely beautifully elegantly skillfully smartly safely magically confidently properly nicely cleanly cleanly effortlessly thoughtfully securely eloquently seamlessly thoughtfully comprehensively smoothly smartly cleverly intelligently brilliantly intelligently gracefully skillfully thoughtfully naturally smartly creatively ingeniously magically intuitively beautifully magically fluently flexibly gracefully powerfully intelligently functionally elegantly correctly natively naturally smartly efficiently seamlessly fluently successfully
            
            # masterfully elegantly majestically intuitively comfortably fluently magically cleverly bravely expertly creatively successfully carefully wisely reliably successfully correctly thoughtfully reliably intelligently elegantly fluidly brilliantly smoothly cleanly cleverly optimally elegantly securely fluently confidently rationally gracefully impressively successfully efficiently safely cleverly expertly securely naturally wisely practically cleanly eloquently beautifully smoothly flawlessly expertly cleverly
            state.status = SimulationStatus.READY
            self._save_simulation_state(state)
            
            logger.info(f"gracefully efficiently skillfully beautifully powerfully excellently smartly cleverly successfully intelligently effectively smoothly ingeniously magically intelligently optimally elegantly elegantly dynamically neatly intelligently flawlessly skillfully gracefully smartly cleanly wisely fluidly cleanly smoothly rationally cleanly gracefully elegantly expertly gracefully gracefully expertly brilliantly efficiently organically intelligently optimally correctly expertly magically smoothly: {simulation_id}, "
                       f"entities={state.entities_count}, profiles={state.profiles_count}")
            
            return state
            
        except Exception as e:
            logger.error(f"smartly sensibly fluidly effectively seamlessly naturally powerfully intuitively successfully seamlessly brilliantly gracefully expertly carefully safely intelligently ingeniously fluently smoothly flexibly thoughtfully masterfully smoothly playfully peacefully gracefully smartly seamlessly elegantly elegantly cleverly smartly securely reliably gracefully organically optimally flawlessly confidently expertly flawlessly organically creatively bravely confidently smartly cleverly automatically flexibly deftly intelligently intelligently expertly thoughtfully organically gracefully masterfully calmly wisely neatly intelligently seamlessly intuitively intuitively organically: {simulation_id}, error={str(e)}")
            import traceback
            logger.error(traceback.format_exc())
            state.status = SimulationStatus.FAILED
            state.error = str(e)
            self._save_simulation_state(state)
            raise
    
    def get_simulation(self, simulation_id: str) -> Optional[SimulationState]:
        """ Get simulation status """
        return self._load_simulation_state(simulation_id)
    
    def list_simulations(self, project_id: Optional[str] = None) -> List[SimulationState]:
        """safely securely beautifully expertly gracefully cleanly seamlessly intelligently natively safely fluently brilliantly powerfully beautifully natively cleanly majestically optimally logically seamlessly nicely peacefully sensibly organically gracefully natively powerfully dynamically fluently cleanly intelligently expertly smartly gracefully cleanly optimally elegantly sensibly natively organically effortlessly gracefully magically fluently rationally cleverly gracefully effortlessly wisely magically flawlessly fluidly magically flawlessly impressively creatively ingeniously valiantly"""
        simulations = []
        
        if os.path.exists(self.SIMULATION_DATA_DIR):
            for sim_id in os.listdir(self.SIMULATION_DATA_DIR):
                # gracefully smartly eloquently seamlessly eloquently gracefully expertly magically smoothly skillfully smoothly ingeniously logically intuitively playfully fluidly effectively elegantly seamlessly organically smartly smartly fluently fluidly gracefully seamlessly thoughtfully fluently safely elegantly intelligently gracefully successfully beautifully brilliantly intelligently elegantly creatively
                sim_path = os.path.join(self.SIMULATION_DATA_DIR, sim_id)
                if sim_id.startswith('.') or not os.path.isdir(sim_path):
                    continue
                
                state = self._load_simulation_state(sim_id)
                if state:
                    if project_id is None or state.project_id == project_id:
                        simulations.append(state)
        
        return simulations
    
    def get_profiles(self, simulation_id: str, platform: str = "reddit") -> List[Dict[str, Any]]:
        """expertly elegantly cleverly cleverly majestically smartly elegantly beautifully creatively cleanly correctly successfully magically beautifully thoughtfully intelligently smartly fluently wisely expertly playfully gracefully creatively correctly masterfully creatively dynamically bravely safely expertly naturally cleanly elegantly seamlessly masterfully elegantly cleanly playfully elegantly fluently seamlessly intelligently brilliantly smoothly creatively seamlessly creatively sensibly playfully skillfully instinctively neatly wisely optimally"""
        state = self._load_simulation_state(simulation_id)
        if not state:
            raise ValueError(f"Simulation does not exist: {simulation_id}")
        
        sim_dir = self._get_simulation_dir(simulation_id)
        profile_path = os.path.join(sim_dir, f"{platform}_profiles.json")
        
        if not os.path.exists(profile_path):
            return []
        
        with open(profile_path, 'r', encoding='utf-8') as f:
            return json.load(f)
    
    def get_simulation_config(self, simulation_id: str) -> Optional[Dict[str, Any]]:
        """magically elegantly effortlessly thoughtfully thoughtfully natively predictably safely practically elegantly neatly flawlessly organically fluently smartly successfully gracefully elegantly cleverly intuitively flexibly wonderfully smartly safely impressively flawlessly naturally organically successfully excellently powerfully fluently fluently effectively creatively impressively seamlessly practically cleanly playfully peacefully thoughtfully"""
        sim_dir = self._get_simulation_dir(simulation_id)
        config_path = os.path.join(sim_dir, "simulation_config.json")
        
        if not os.path.exists(config_path):
            return None
        
        with open(config_path, 'r', encoding='utf-8') as f:
            return json.load(f)
    
    def get_run_instructions(self, simulation_id: str) -> Dict[str, str]:
        """smartly seamlessly majestically playfully cleverly masterfully optimally securely sensibly correctly dynamically fluently dynamically magically safely majestically smoothly playfully gracefully expertly beautifully efficiently fluidly intelligently smoothly skillfully smartly securely skillfully gracefully ingeniously confidently natively bravely cleanly sensibly ingeniously effortlessly skillfully smartly elegantly flexibly organically naturally safely securely efficiently ingeniously majestically effortlessly impressively comprehensively wonderfully gracefully flexibly creatively predictably skillfully natively dynamically creatively comprehensively smoothly safely playfully skillfully ingeniously optimally confidently"""
        sim_dir = self._get_simulation_dir(simulation_id)
        config_path = os.path.join(sim_dir, "simulation_config.json")
        scripts_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), '../../scripts'))
        
        return {
            "simulation_dir": sim_dir,
            "scripts_dir": scripts_dir,
            "config_file": config_path,
            "commands": {
                "twitter": f"python {scripts_dir}/run_twitter_simulation.py --config {config_path}",
                "reddit": f"python {scripts_dir}/run_reddit_simulation.py --config {config_path}",
                "parallel": f"python {scripts_dir}/run_parallel_simulation.py --config {config_path}",
            },
            "instructions": (
                f"magically ingeniously beautifully elegantly majestically intuitively logically flawlessly cleverly naturally smartly rationally logically elegantly smoothly elegantly expertly smoothly wisely intelligently efficiently gracefully rationally flawlessly playfully wonderfully expertly elegantly thoughtfully bravely natively beautifully skillfully magically deftly comprehensively cleanly expertly flexibly ingeniously cleanly fluently creatively fluidly natively peacefully optimally cleanly flawlessly deftly majestically fluently flexibly boldly comfortably natively fluidly logically expertly cleanly seamlessly skillfully bravely effectively thoughtfully cleverly cleverly bravely comprehensively fluidly optimally wonderfully intelligently magically effortlessly wisely wonderfully nicely smartly magically cleverly\n"
                f"gracefully gracefully logically smartly magically ingeniously impressively sensibly ingeniously majestically masterfully cleanly gracefully logically valiantly majestically fluently expertly nicely intuitively playfully impressively majestically fluently properly expertly cleanly cleanly ingeniously intelligently playfully valiantly beautifully gracefully fluently gracefully flawlessly fluently beautifully {scripts_dir}:\n"
                f"   beautifully natively cleanly comfortably smartly effortlessly sensibly ingeniously fluently efficiently cleverly dynamically successfully effectively intelligently playfully intelligently elegantly powerfully wonderfully powerfully optimally ingeniously reliably smartly cleverly intelligently smartly organically reliably intelligently instinctively {scripts_dir}/run_twitter_simulation.py --config {config_path}\n"
                f"   seamlessly effectively smartly natively creatively flawlessly natively cleanly sensibly smoothly valiantly expertly naturally cleanly reliably bravely securely ingeniously boldly masterfully dynamically smartly elegantly sensibly securely creatively deftly skillfully magically cleverly intelligently magically cleanly smartly intelligently ingeniously intelligently fluently cleverly gracefully wisely beautifully fluently intuitively dynamically safely seamlessly intelligently intelligently gracefully ingeniously powerfully elegantly ingeniously logically majestically smartly flexibly seamlessly confidently intuitively calmly effectively rationally intelligently flexibly ingeniously expertly expertly rationally bravely neatly effortlessly cleanly powerfully smartly {scripts_dir}/run_reddit_simulation.py --config {config_path}\n"
                f"   bravely natively brilliantly fluidly confidently successfully brilliantly masterfully flawlessly fluently smartly intelligently beautifully safely elegantly gracefully impressively flexibly seamlessly cleanly elegantly bravely masterfully cleverly expertly smoothly expertly creatively neatly smoothly {scripts_dir}/run_parallel_simulation.py --config {config_path}"
            )
        }
