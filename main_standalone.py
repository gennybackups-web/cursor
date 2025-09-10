#!/usr/bin/env python3
"""
MiniLab Main Service - Standalone Version CORRECTED v5.3 - SYSTEMCOORDINATOR INTEGRATION
===========================================================================================

Versione standalone CORRETTA con integrazione SystemCoordinator v3.0 Monitor/Supervisor:
- Import relativi dei package esistenti (photo/, comands/, etc.)
- Path resolution per tutti i moduli
- Stub solo quando necessario
- CORRETTO: RedisManager e altri oggetti NON chiamati come funzioni
- NUOVO: Integrazione SystemCoordinator come Monitor/Supervisor

✅ ARCHITETTURA CORRETTA v5.3:
- main_standalone.py = DRIVER PRINCIPALE (controlla flusso)
- SystemCoordinator = MONITOR/SUPERVISOR (fornisce servizi)
- Main decide cosa fare, Coordinator monitora e consiglia

✅ NUOVO v5.3: SystemCoordinator Integration
- Health monitoring continuo con background threads
- Hardware status monitoring per decisioni
- Recovery services on-demand
- Experiment monitoring durante cicli automatici
- Emergency handling e safety monitoring

✅ MANTIENE da v5.2:
- Recovery Integration (RecoveryManager, SystemRecovery, EmergencyHandler)
- LED Server Timeout Optimization (Fix P1.1)
- AUTOMATIC PHOTO CYCLES
- Hardware check automatico dopo inizializzazione

✅ MANTIENE da v5.1:
- Setup RecoveryManager all'avvio
- Emergency shutdown callbacks
- Boot tracking registration

✅ NUOVO v5.3: STATISTICS INTEGRATION
- Integrazione StatisticsManager per tracking globale
- Metriche esperimento (tempi, cicli, efficienza)
- Recovery state delle statistiche
- Report finali automatici

UTILIZZO:
# Modalità automatica con monitoring
export MINILAB_DISABLE_COMMANDS=true
cd ~/Minilab_28072025/src/python/main
python3 main_standalone.py

# Modalità normale con monitoring
unset MINILAB_DISABLE_COMMANDS
cd ~/Minilab_28072025/src/python/main
python3 main_standalone.py
"""

import sys
import time
import os
import threading
import inspect
import json
from pathlib import Path

# === SETUP PATH AUTOMATICO ===
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
PYTHON_SRC_DIR = os.path.dirname(SCRIPT_DIR)
PROJECT_ROOT = os.path.dirname(os.path.dirname(PYTHON_SRC_DIR))

# Aggiungi al Python path TUTTI i package necessari
paths_to_add = [
    PYTHON_SRC_DIR,  # Root per import diretti
    os.path.join(PYTHON_SRC_DIR, 'photo'),      # Package photo
    os.path.join(PYTHON_SRC_DIR, 'comands'),    # Package comands  
    os.path.join(PYTHON_SRC_DIR, 'utilities'),  # Package utilities
    os.path.join(PYTHON_SRC_DIR, 'core'),       # Package core
    os.path.join(PYTHON_SRC_DIR, 'hardware'),   # Package hardware
    os.path.join(PYTHON_SRC_DIR, 'initialization'), # Package initialization
    os.path.join(PYTHON_SRC_DIR, 'legacy'),     # Package legacy
    os.path.join(PYTHON_SRC_DIR, 'main'),       # Package main
    os.path.join(PYTHON_SRC_DIR, 'monitoring'), # Package monitoring
    os.path.join(PYTHON_SRC_DIR, 'recovery'),   # Package recovery
]

for path in paths_to_add:
    if os.path.exists(path) and path not in sys.path:
        sys.path.insert(0, path)

os.chdir(PYTHON_SRC_DIR)

print(f"🔧 MiniLab Standalone Setup v5.3 - SystemCoordinator Integration:")
print(f"   📁 Script: {SCRIPT_DIR}")
print(f"   📁 Python: {PYTHON_SRC_DIR}")
print(f"   📁 Project: {PROJECT_ROOT}")
print(f"   📁 Working: {os.getcwd()}")
print(f"   📁 Paths aggiunti: {len(paths_to_add)}")

# === VERIFICA ESISTENZA MODULI ===
def check_module_exists(module_path):
    """Verifica se un modulo esiste fisicamente"""
    return os.path.exists(module_path)

print("📋 Verifica moduli esistenti:")
modules_info = {
    'photo/photo_cycle_manager.py': os.path.join(PYTHON_SRC_DIR, 'photo', 'photo_cycle_manager.py'),
    'photo/manual_photo_handler.py': os.path.join(PYTHON_SRC_DIR, 'photo', 'manual_photo_handler.py'),
    'photo/photo_acquisition.py': os.path.join(PYTHON_SRC_DIR, 'photo', 'photo_acquisition.py'),
    'comands/command_handler.py': os.path.join(PYTHON_SRC_DIR, 'comands', 'command_handler.py'),
    'comands/command_processor.py': os.path.join(PYTHON_SRC_DIR, 'comands', 'command_processor.py'),
    'comands/command_validator.py': os.path.join(PYTHON_SRC_DIR, 'comands', 'command_validator.py'),
    # Recovery modules
    'monitoring/recovery_manager.py': os.path.join(PYTHON_SRC_DIR, 'monitoring', 'recovery_manager.py'),
    'recovery/system_recovery.py': os.path.join(PYTHON_SRC_DIR, 'recovery', 'system_recovery.py'),
    'recovery/emergency_handler.py': os.path.join(PYTHON_SRC_DIR, 'recovery', 'emergency_handler.py'),
    # Statistics modules
    'monitoring/statistics_manager.py': os.path.join(PYTHON_SRC_DIR, 'monitoring', 'statistics_manager.py'),
    # SystemCoordinator
    'main/system_coordinator.py': os.path.join(PYTHON_SRC_DIR, 'main', 'system_coordinator.py'),
}

for name, path in modules_info.items():
    exists = check_module_exists(path)
    print(f"   {'✅' if exists else '❌'} {name}")

# === IMPORT DIRETTO DEI MODULI ===
def load_module_from_file(filepath, module_name):
    """Carica un modulo Python direttamente da file con patch per import relativi CORRETTE"""
    import importlib.util
    
    if not os.path.exists(filepath):
        raise FileNotFoundError(f"Modulo non trovato: {filepath}")
    
    # Leggi il contenuto del file
    with open(filepath, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # PATCH COMPLETE per import relativi - VERSIONE CORRETTA v5.3
    patches = {
        # === UTILITIES IMPORTS ===
        'from .logging_utils import': 'from logging_utils import',
        'from .redis_utils import': 'from redis_utils import',
        'from .signal_handlers import': 'from signal_handlers import',
        'from .time_utils import': 'from time_utils import',
        
        # === CORE IMPORTS ===  
        'from .system_control import': 'from system_control import',
        'from .phase_manager import': 'from phase_manager import',
        'from .config_manager import': 'from config_manager import',
        'from .injection_manager import': 'from injection_manager import',
        
        # === COMMANDS IMPORTS ===
        'from .command_processor import': 'from command_processor import',
        'from .command_validator import': 'from command_validator import',
        'from .command_handler import': 'from command_handler import',
        
        # === INITIALIZATION IMPORTS ===
        'from .validation_manager import': 'from validation_manager import',
        'from .system_initializer import': 'from system_initializer import',
        
        # === RECOVERY IMPORTS ===
        'from .recovery_manager import': 'from recovery_manager import',
        'from .system_recovery import': 'from system_recovery import',
        'from .emergency_handler import': 'from emergency_handler import',
        
        # === STATISTICS IMPORTS ===
        'from .statistics_manager import': 'from statistics_manager import',
        
        # === DOUBLE DOT IMPORTS (../) ===
        'from ..utilities.logging_utils import': 'from logging_utils import',
        'from ..utilities.redis_utils import': 'from redis_utils import',
        'from ..utilities.signal_handlers import': 'from signal_handlers import',
        'from ..utilities.time_utils import': 'from time_utils import',
        
        'from ..core.system_control import': 'from system_control import',
        'from ..core.phase_manager import': 'from phase_manager import',
        'from ..core.config_manager import': 'from config_manager import',
        'from ..core.injection_manager import': 'from injection_manager import',
        
        'from ..hardware.led_controller import': 'from led_controller import',
        'from ..hardware.motor_controller import': 'from motor_controller import',
        
        'from ..comands.command_handler import': 'from command_handler import',
        'from ..comands.command_processor import': 'from command_processor import',
        'from ..comands.command_validator import': 'from command_validator import',
        
        'from ..initialization.system_initializer import': 'from system_initializer import',
        'from ..initialization.validation_manager import': 'from validation_manager import',
        
        'from ..legacy.xml_utils_and_validation import': 'from xml_utils_and_validation import',
        'from ..legacy.utils import': 'from utils import',
        
        # RECOVERY DOUBLE DOT IMPORTS
        'from ..monitoring.recovery_manager import': 'from recovery_manager import',
        'from ..recovery.system_recovery import': 'from system_recovery import',
        'from ..recovery.emergency_handler import': 'from emergency_handler import',
        
        # === STATISTICS DOUBLE DOT IMPORTS ===
        'from ..statistics.statistics_manager import': 'from statistics_manager import',
        
        # === PHOTO IMPORTS - CORRETTI PER PACKAGE ESISTENTE ===
        'from ..photo.photo_cycle_manager import': 'from photo_cycle_manager import',
        'from ..photo.manual_photo_handler import': 'from manual_photo_handler import', 
        'from ..photo.photo_acquisition import': 'from photo_acquisition import',
        'from ..photo.photo_recovery import': 'from photo_recovery import',
        
        # === PATCH SPECIALE per import nascosti ===
        'from redis_utils import get_redis_manager, RedisLock': 'from redis_utils import get_redis_manager, RedisLock',
        'from system_control import get_system_control': 'from system_control import get_system_control',
        'from led_controller import send_led_command, handle_led_command_error': 'from led_controller import send_led_command, handle_led_command_error',
        
        # === PATCH AGGRESSIVE per tutti i possibili import relativi ===
        'from . import': 'import',
        'from .. import': 'import',
        'from ... import': 'import',
        'from ....': 'from',
        
        # === CORREZIONE VALIDATION MANAGER ===
        'from .validation_manager import get_validation_manager': 'from validation_manager import ValidationManager as get_validation_manager',
        'from validation_manager import get_validation_manager': 'from validation_manager import ValidationManager as get_validation_manager',
        
        # === PATH E CONFIGURAZIONE ===
        'Path(__file__).parent': f'Path("{filepath}").parent',
        '__import__(\'time\').time()': 'int(__import__(\'time\').time())',
        'Minilab_16062025': 'Minilab_28072025',
        '/home/falco/Minilab_16062025': '/home/falco/Minilab_28072025',
        
        # === PATCH SPECIALE per command_handler ===
        'def get_command_handler():': '''def get_command_handler():
    """Alias per compatibilità - v2.1"""
    return get_command_handler_integrated()

def get_command_handler_original():''',
    }
    
    # Applica le patch
    patched_content = content
    patches_applied = []
    
    for old_import, new_import in patches.items():
        if old_import in patched_content:
            patched_content = patched_content.replace(old_import, new_import)
            patches_applied.append((old_import, new_import))
    
    if patches_applied and module_name in ['photo_cycle_manager', 'system_coordinator']:
        print(f"   🔧 Patch applicate a {module_name}:")
        for old, new in patches_applied[:2]:
            print(f"      {old} → {new}")
        if len(patches_applied) > 2:
            print(f"      ... e altre {len(patches_applied) - 2} patch")
    
    # Crea un modulo temporaneo
    spec = importlib.util.spec_from_loader(module_name, loader=None)
    module = importlib.util.module_from_spec(spec)
    
    # Aggiungi al sys.modules per import interni
    sys.modules[module_name] = module
    
    # Setup modulo
    module.__dict__['__file__'] = filepath
    module.__dict__['__name__'] = module_name  
    module.__dict__['__package__'] = None
    
    # Esegui il codice patchato
    try:
        exec(patched_content, module.__dict__)
    except Exception as e:
        print(f"   ⚠️ Errore esecuzione {module_name}: {e}")
        # Continua comunque, potrebbe essere solo un warning
    
    return module

# === CARICAMENTO MODULI CON DEPENDENCY RESOLUTION ===
print("📦 Caricamento moduli con dependency resolution...")

modules_loaded = {}
modules_failed = {}

def safe_load_module(filepath, module_name, dependencies=None, optional=False):
    """Carica un modulo in modo sicuro con controllo dipendenze"""
    
    # Controlla se esiste fisicamente
    if not os.path.exists(filepath):
        if not optional:
            print(f"   ❌ {module_name} - file non trovato: {filepath}")
        modules_failed[module_name] = f"File non trovato: {filepath}"
        return None
    
    # Controlla dipendenze
    if dependencies:
        missing_deps = [dep for dep in dependencies if dep not in modules_loaded or modules_loaded[dep] is None]
        if missing_deps:
            if not optional:
                print(f"   ⚠️ {module_name} - dipendenze mancanti: {missing_deps}")
            return None
    
    try:
        module = load_module_from_file(filepath, module_name)
        modules_loaded[module_name] = module
        print(f"   ✅ {module_name}")
        return module
        
    except Exception as e:
        print(f"   ❌ {module_name} fallito: {str(e)[:100]}...")
        modules_failed[module_name] = str(e)
        modules_loaded[module_name] = None
        return None

# === CARICAMENTO IN FASI ===
try:
    # FASE 1: Utilities base (nessuna dipendenza)
    print("📦 Fase 1: Utilities base")
    logging_utils = safe_load_module(
        os.path.join(PYTHON_SRC_DIR, 'utilities', 'logging_utils.py'), 
        'logging_utils'
    )
    
    redis_utils = safe_load_module(
        os.path.join(PYTHON_SRC_DIR, 'utilities', 'redis_utils.py'),
        'redis_utils',
        ['logging_utils']
    )
    
    signal_handlers = safe_load_module(
        os.path.join(PYTHON_SRC_DIR, 'utilities', 'signal_handlers.py'),
        'signal_handlers',
        ['logging_utils']
    )
    
    # FASE 1.5: Statistics Manager
    print("📦 Fase 1.5: Statistics Manager")
    statistics_manager = safe_load_module(
        os.path.join(PYTHON_SRC_DIR, 'monitoring', 'statistics_manager.py'),
        'statistics_manager',
        ['logging_utils', 'redis_utils'], optional=True
    )
    
    # FASE 2: Core modules
    print("📦 Fase 2: Core modules")
    system_control = safe_load_module(
        os.path.join(PYTHON_SRC_DIR, 'core', 'system_control.py'),
        'system_control',
        ['logging_utils']
    )
    
    phase_manager = safe_load_module(
        os.path.join(PYTHON_SRC_DIR, 'core', 'phase_manager.py'),
        'phase_manager',
        ['system_control', 'logging_utils', 'redis_utils']
    )
    
    config_manager = safe_load_module(
        os.path.join(PYTHON_SRC_DIR, 'core', 'config_manager.py'),
        'config_manager',
        ['logging_utils', 'redis_utils']
    )
    
    injection_manager = safe_load_module(
        os.path.join(PYTHON_SRC_DIR, 'core', 'injection_manager.py'),
        'injection_manager',
        ['phase_manager', 'logging_utils', 'redis_utils']
    )
    
    # FASE 2.5: Recovery modules (early loading)
    print("📦 Fase 2.5: Recovery modules")
    recovery_manager = safe_load_module(
        os.path.join(PYTHON_SRC_DIR, 'monitoring', 'recovery_manager.py'),
        'recovery_manager',
        ['logging_utils', 'redis_utils'], optional=True
    )
    
    system_recovery = safe_load_module(
        os.path.join(PYTHON_SRC_DIR, 'recovery', 'system_recovery.py'),
        'system_recovery',
        ['logging_utils', 'redis_utils', 'system_control', 'phase_manager'], optional=True
    )
    
    emergency_handler = safe_load_module(
        os.path.join(PYTHON_SRC_DIR, 'recovery', 'emergency_handler.py'),
        'emergency_handler',
        ['logging_utils', 'redis_utils'], optional=True
    )
    
    # FASE 3: Photo modules
    print("📦 Fase 3: Photo modules")
    photo_cycle_manager = safe_load_module(
        os.path.join(PYTHON_SRC_DIR, 'photo', 'photo_cycle_manager.py'),
        'photo_cycle_manager',
        ['logging_utils', 'redis_utils'], optional=True
    )
    
    manual_photo_handler = safe_load_module(
        os.path.join(PYTHON_SRC_DIR, 'photo', 'manual_photo_handler.py'),
        'manual_photo_handler',
        ['logging_utils'], optional=True
    )
    
    photo_acquisition = safe_load_module(
        os.path.join(PYTHON_SRC_DIR, 'photo', 'photo_acquisition.py'),
        'photo_acquisition',
        ['logging_utils', 'redis_utils'], optional=True
    )
    
    # FASE 4: Legacy modules  
    print("📦 Fase 4: Legacy modules")
    utils = safe_load_module(
        os.path.join(PYTHON_SRC_DIR, 'legacy', 'utils.py'),
        'utils', optional=True
    )
    
    xml_utils_and_validation = safe_load_module(
        os.path.join(PYTHON_SRC_DIR, 'legacy', 'xml_utils_and_validation.py'),
        'xml_utils_and_validation',
        ['utils'], optional=True
    )
    
    # FASE 5: Command system
    print("📦 Fase 5: Command system")
    command_processor = safe_load_module(
        os.path.join(PYTHON_SRC_DIR, 'comands', 'command_processor.py'),
        'command_processor',
        ['logging_utils', 'redis_utils', 'system_control']
    )
    
    command_validator = safe_load_module(
        os.path.join(PYTHON_SRC_DIR, 'comands', 'command_validator.py'),
        'command_validator',
        ['logging_utils', 'system_control', 'phase_manager']
    )
    
    command_handler = safe_load_module(
        os.path.join(PYTHON_SRC_DIR, 'comands', 'command_handler.py'),
        'command_handler',
        ['command_processor', 'command_validator', 'logging_utils', 'redis_utils']
    )
    
    # FASE 6: Initialization modules
    print("📦 Fase 6: Initialization modules")
    validation_manager = safe_load_module(
        os.path.join(PYTHON_SRC_DIR, 'initialization', 'validation_manager.py'),
        'validation_manager',
        ['logging_utils'], optional=True
    )
    
    system_initializer = safe_load_module(
        os.path.join(PYTHON_SRC_DIR, 'initialization', 'system_initializer.py'),
        'system_initializer',
        ['validation_manager', 'logging_utils', 'redis_utils', 'phase_manager', 'config_manager'], 
        optional=True
    )
    
    # FASE 7: Hardware
    print("📦 Fase 7: Hardware modules")
    led_controller = safe_load_module(
        os.path.join(PYTHON_SRC_DIR, 'hardware', 'led_controller.py'),
        'led_controller',
        ['logging_utils', 'redis_utils']
    )
    
    # FASE 8: SystemCoordinator (NUOVO v5.3)
    print("📦 Fase 8: SystemCoordinator")
    system_coordinator = safe_load_module(
        os.path.join(PYTHON_SRC_DIR, 'main', 'system_coordinator.py'),
        'system_coordinator',
        ['logging_utils', 'redis_utils', 'system_control', 'phase_manager', 
         'config_manager', 'led_controller'], 
        optional=True
    )
    
    print("📦 Caricamento completato")
    print(f"   ✅ Moduli caricati: {len([m for m in modules_loaded.values() if m is not None])}")
    print(f"   ❌ Moduli falliti: {len(modules_failed)}")
    
    if modules_failed:
        print("   📋 Moduli falliti:")
        for name, error in list(modules_failed.items())[:3]:
            print(f"      • {name}: {error[:50]}...")

except Exception as e:
    print(f"❌ Errore fatale caricamento moduli: {e}")
    sys.exit(1)

# === CREAZIONE STUB SICURI ===
def create_stub(name):
    """Crea uno stub funzionale per moduli mancanti"""
    class StubClass:
        def __init__(self, *args, **kwargs):
            self.name = name
            self.is_stub = True
            
        def __getattr__(self, item):
            def stub_method(*args, **kwargs):
                print(f"⚠️ Stub {self.name}.{item}() chiamato")
                return True
            return stub_method
            
        def __call__(self, *args, **kwargs):
            return self
    
    return StubClass

# === GETTER FUNCTIONS SICURE ===
def safe_getter(module, class_name, default_class=None):
    """Crea getter sicuri che gestiscono moduli mancanti"""
    if module and hasattr(module, f'get_{class_name.lower()}'):
        return getattr(module, f'get_{class_name.lower()}')
    elif module and hasattr(module, class_name):
        cls = getattr(module, class_name)
        return lambda *args, **kwargs: cls(*args, **kwargs)
    else:
        stub_cls = default_class or create_stub(class_name)
        return lambda *args, **kwargs: stub_cls(*args, **kwargs)

# Assegna i getter
get_logger = logging_utils.get_logger if logging_utils else lambda name, path=None: print
log_event = logging_utils.log_event if logging_utils else lambda msg, category="STUB": print(f"[{category}] {msg}")
get_redis_manager = safe_getter(redis_utils, 'RedisManager')
setup_signal_handlers = signal_handlers.setup_signal_handlers if signal_handlers else lambda *args: print("⚠️ Signal handlers stub")
get_system_control = safe_getter(system_control, 'SystemControl')  
get_phase_manager = safe_getter(phase_manager, 'PhaseManager')
get_config_manager = safe_getter(config_manager, 'ConfigManager')
get_injection_manager = safe_getter(injection_manager, 'InjectionManager')
get_command_handler = safe_getter(command_handler, 'CommandHandler')
get_system_initializer = safe_getter(system_initializer, 'SystemInitializer')
get_led_controller = safe_getter(led_controller, 'LEDController')

# NUOVO v5.3: SystemCoordinator getter
get_system_coordinator = safe_getter(system_coordinator, 'SystemCoordinator')

# Recovery getters
get_recovery_manager = safe_getter(recovery_manager, 'RecoveryManager')
get_system_recovery = safe_getter(system_recovery, 'SystemRecovery') 
get_emergency_handler = safe_getter(emergency_handler, 'EmergencyHandler')

# Photo getters
get_photo_acquisition = safe_getter(photo_acquisition, 'PhotoAcquisition') if photo_acquisition else None
get_photo_cycle_manager = safe_getter(photo_cycle_manager, 'PhotoCycleManager') if photo_cycle_manager else None

# Statistics getters
get_statistics_manager = safe_getter(statistics_manager, 'StatisticsManager') if statistics_manager else None

# SystemPhase enum
if phase_manager and hasattr(phase_manager, 'SystemPhase'):
    SystemPhase = phase_manager.SystemPhase
else:
    class SystemPhase:
        EMERGENCY = "emergency"
        TERMINATED = "terminated"
        IDLE = "idle"

print("🔧 Setup getters completato")

# === LOGGER ===
logger = get_logger("MainService", "/home/falco/Minilab_28072025/log/Main_process.log")

# === CLASSE PRINCIPALE CORRETTA v5.3 - SYSTEMCOORDINATOR INTEGRATION ===
class MiniLabMainService:
    """Servizio principale MiniLab - versione standalone v5.3 con SystemCoordinator Integration"""
    
    def __init__(self):
        print("🚀 Inizializzazione MiniLab Service v5.3 - SystemCoordinator Integration...")
        
        # Flag controllo comandi e modalità automatica
        self.disable_commands = os.getenv('MINILAB_DISABLE_COMMANDS', 'false').lower() == 'true'
        
        if self.disable_commands:
            print("⚠️ COMANDI ESTERNI DISABILITATI - modalità autonoma")
        else:
            print("📡 Comandi esterni abilitati - modalità normale")
        
        # CORRETTO: NON chiamare come funzioni!
        self.redis_manager = get_redis_manager()
        self.system_control = get_system_control()
        self.phase_manager = get_phase_manager()
        self.config_manager = get_config_manager()
        self.command_handler = get_command_handler()
        self.system_initializer = get_system_initializer()
        self.led_controller = get_led_controller()
        
        # NUOVO v5.3: SystemCoordinator come Monitor/Supervisor
        self.system_coordinator = get_system_coordinator()
        self.coordinator_available = (self.system_coordinator and 
                                    not getattr(self.system_coordinator, 'is_stub', False))
        
        # Recovery components
        self.recovery_manager = None
        self.system_recovery = None
        self.emergency_handler = None
        self.recovery_initialized = False
        
        # Statistics Manager
        self.statistics_manager = None
        self.stats_initialized = False
        
        self.config = {}
        self.is_running = False
        
        # Risultati inizializzazione per controllo hardware
        self.last_results = {}
        
        # Setup recovery components
        self._setup_recovery_components()
        
        # Setup statistics manager
        self._setup_statistics_manager()
        
        print(f"✅ Inizializzazione completata - Coordinator disponibile: {self.coordinator_available}")
    
    def _setup_statistics_manager(self):
        """Setup StatisticsManager per tracking globale"""
        try:
            print("📊 Setup Statistics Manager...")
            
            # Check availability - CORRETTO: verifica get_statistics_manager function
            if not get_statistics_manager:
                print("⚠️ StatisticsManager not available - operating without statistics")
                self.stats_initialized = False
                return
            
            # Initialize StatisticsManager with Redis connection for compatibility
            redis_connection = None
            if self.redis_manager and not getattr(self.redis_manager, 'is_stub', False):
                # Get Redis client for compatibility with existing system
                if hasattr(self.redis_manager, 'client'):
                    redis_connection = self.redis_manager.client
                elif hasattr(self.redis_manager, 'redis_client'):
                    redis_connection = self.redis_manager.redis_client
                elif hasattr(self.redis_manager, 'get_client'):
                    try:
                        redis_connection = self.redis_manager.get_client()
                    except Exception as e:
                        print(f"⚠️ Error getting Redis client for statistics: {e}")
            
            # Initialize StatisticsManager - CORRETTO: chiamata singola
            if redis_connection:
                try:
                    self.statistics_manager = get_statistics_manager(redis_connection=redis_connection)
                    self.stats_initialized = True
                    print("✅ StatisticsManager initialized with Redis connection")
                except Exception as e:
                    print(f"⚠️ StatisticsManager initialization with Redis failed: {e}")
                    try:
                        self.statistics_manager = get_statistics_manager()
                        self.stats_initialized = True
                        print("✅ StatisticsManager initialized (fallback mode)")
                    except Exception as e2:
                        print(f"❌ StatisticsManager fallback also failed: {e2}")
                        self.stats_initialized = False
            else:
                print("⚠️ Redis not available for StatisticsManager - trying without it")
                try:
                    self.statistics_manager = get_statistics_manager()
                    self.stats_initialized = True
                    print("✅ StatisticsManager initialized without Redis")
                except Exception as e:
                    print(f"❌ StatisticsManager initialization failed: {e}")
                    self.stats_initialized = False
            
            if self.stats_initialized:
                print("✅ Statistics system ready for experiment tracking")
            else:
                print("⚠️ Statistics tracking will be disabled")
                
        except Exception as e:
            print(f"❌ Statistics setup error: {e}")
            self.stats_initialized = False
    
    def _get_led_status(self) -> dict:
        """Get LED status per smart timeout"""
        try:
            if not hasattr(self, 'led_controller') or getattr(self.led_controller, 'is_stub', False):
                return {"service_ready": False, "service_state": "unavailable"}
            
            # Try to get status from LED controller
            if hasattr(self.led_controller, 'get_status'):
                status = self.led_controller.get_status()
                return status if isinstance(status, dict) else {"service_ready": False, "service_state": "unknown"}
            
            # Try to get status from Redis
            if self.redis_manager and not getattr(self.redis_manager, 'is_stub', False):
                led_status = self.redis_manager.safe_get("minilab:hardware:led_strip:Status")
                led_service_active = self.redis_manager.safe_get("minilab:hardware:led_strip:ServiceActive")
                
                return {
                    "service_ready": led_service_active == "true",
                    "service_state": led_status or "unknown",
                    "service_active": led_service_active == "true"
                }
            
            return {"service_ready": False, "service_state": "no_data"}
            
        except Exception as e:
            logger.debug(f"LED status check error: {e}")
            return {"service_ready": False, "service_state": "error"}
    
    def _wait_for_led_server_smart(self, max_attempts=15):
        """Attesa LED server con timeout intelligente e accept fallback"""
        logger.info("Checking LED server readiness with smart timeout...")
        
        for attempt in range(max_attempts):
            try:
                if hasattr(self, 'led_controller') and self.led_controller:
                    status = self._get_led_status()
                    
                    if status.get("service_ready"):
                        logger.info(f"LED server ready after {attempt * 2}s")
                        return True
                    
                    elif status.get("service_state") == "Ready" and attempt > 5:
                        logger.warning("LED server stuck in Ready state - accepting as functional")
                        logger.info("LED hardware appears operational, continuing...")
                        return True
                    
                    elif attempt > 10:
                        logger.error("LED server timeout exceeded - system will continue without LED")
                        logger.info("LED functionality may be limited but system operational")
                        return False
                    
                    if attempt % 5 == 0 and attempt > 0:
                        state = status.get("service_state", "unknown")
                        logger.info(f"LED server status: {state} (attempt {attempt}/{max_attempts})")
                        
                else:
                    if attempt > 3:
                        logger.warning("LED controller not available - system will continue")
                        return False
                
                time.sleep(2)
                
            except Exception as e:
                logger.debug(f"LED check error (attempt {attempt}): {e}")
                if attempt > 5:
                    logger.warning("LED server check errors - continuing without LED")
                    return False
                    
        logger.warning("LED server not ready after all attempts - system continues")
        return False
        
    def _setup_recovery_components(self):
        """Setup recovery components con RecoveryManager initialization fix"""
        try:
            print("🔧 Setup recovery components...")
            
            # Check availability
            if (not recovery_manager or getattr(recovery_manager, 'is_stub', False) or
                not system_recovery or getattr(system_recovery, 'is_stub', False)):
                print("⚠️ Recovery modules not available - operating in basic mode")
                
                if hasattr(self, 'led_controller'):
                    print("🔧 Checking LED server (no recovery mode)...")
                    led_ready = self._wait_for_led_server_smart()
                    if led_ready:
                        print("✅ LED server ready (basic mode)")
                    else:
                        print("⚠️ LED server not optimal - system operational without LED")
                
                return
            
            # Setup RecoveryManager with proper redis_client parameter
            if recovery_manager and not getattr(recovery_manager, 'is_stub', False):
                redis_client = None
                if hasattr(self.redis_manager, 'client') and not getattr(self.redis_manager, 'is_stub', False):
                    redis_client = self.redis_manager.client
                elif hasattr(self.redis_manager, 'redis_client') and not getattr(self.redis_manager, 'is_stub', False):
                    redis_client = self.redis_manager.redis_client
                elif hasattr(self.redis_manager, 'get_client') and not getattr(self.redis_manager, 'is_stub', False):
                    try:
                        redis_client = self.redis_manager.get_client()
                    except Exception as e:
                        print(f"⚠️ Error getting Redis client: {e}")
                        
                # Initialize RecoveryManager with redis_client parameter
                if redis_client:
                    try:
                        self.recovery_manager = recovery_manager.RecoveryManager(redis_client)
                        self.recovery_manager.start()
                        print("✅ RecoveryManager initialized and started with redis_client")
                    except Exception as e:
                        print(f"⚠️ RecoveryManager initialization with redis_client failed: {e}")
                        try:
                            self.recovery_manager = recovery_manager.RecoveryManager()
                            self.recovery_manager.start()
                            print("✅ RecoveryManager initialized (fallback mode)")
                        except Exception as e2:
                            print(f"❌ RecoveryManager fallback also failed: {e2}")
                else:
                    print("⚠️ Redis client not available for RecoveryManager - trying without it")
                    try:
                        self.recovery_manager = recovery_manager.RecoveryManager()
                        self.recovery_manager.start()
                        print("✅ RecoveryManager initialized without redis_client")
                    except Exception as e:
                        print(f"❌ RecoveryManager initialization failed: {e}")
            
            # Setup SystemRecovery
            if system_recovery and not getattr(system_recovery, 'is_stub', False):
                try:
                    self.system_recovery = get_system_recovery()
                    print("✅ SystemRecovery initialized")
                except Exception as e:
                    print(f"⚠️ SystemRecovery initialization failed: {e}")
            
            # Setup EmergencyHandler
            if emergency_handler and not getattr(emergency_handler, 'is_stub', False):
                try:
                    self.emergency_handler = get_emergency_handler()
                    if hasattr(self.emergency_handler, 'register_emergency_callback'):
                        self.emergency_handler.register_emergency_callback(
                            lambda reason: self._recovery_emergency_shutdown(reason)
                        )
                        print("✅ EmergencyHandler initialized with callbacks")
                    else:
                        print("✅ EmergencyHandler initialized (no callback support)")
                except Exception as e:
                    print(f"⚠️ EmergencyHandler initialization failed: {e}")
            
            if hasattr(self, 'led_controller'):
                print("🔧 Checking LED server with smart timeout...")
                led_ready = self._wait_for_led_server_smart()
                if led_ready:
                    print("✅ LED server ready for recovery operations")
                else:
                    print("⚠️ Recovery will operate without LED server")
            
            self.recovery_initialized = (self.recovery_manager is not None or 
                                       self.system_recovery is not None or 
                                       self.emergency_handler is not None)
            
            if self.recovery_initialized:
                print("✅ Recovery system initialized successfully")
                self._register_boot_tracking()
            else:
                print("⚠️ Recovery system not fully available")
                
        except Exception as e:
            print(f"❌ Recovery setup error: {e}")
            self.recovery_initialized = False
    
    def _register_boot_tracking(self):
        """Boot tracking registration"""
        try:
            if self.recovery_manager and hasattr(self.recovery_manager, 'boot_tracker'):
                boot_info = self.recovery_manager.boot_tracker.register_boot()
                print(f"✅ Boot registered: ID={boot_info.get('boot_id', 'unknown')}")
                
                logger.info(f"[MainService] 🆔 Boot ID: {boot_info.get('boot_id', 'unknown')}")
                logger.info(f"[MainService] 🔢 Boot count: {boot_info.get('boot_count', 'unknown')}")
                
                if self.recovery_manager.boot_tracker.detect_boot_loop():
                    logger.warning("[MainService] ⚠️ Boot loop detected - applying safety measures")
                    self._handle_boot_loop_detected()
            else:
                print("⚠️ Boot tracking not available")
                
        except Exception as e:
            print(f"⚠️ Boot tracking registration failed: {e}")
    
    def _handle_boot_loop_detected(self):
        """Handle boot loop detection"""
        try:
            logger.warning("[MainService] 🔥 Handling boot loop...")
            
            if self.phase_manager and not getattr(self.phase_manager, 'is_stub', False):
                try:
                    self.phase_manager.set_system_phase("SAFE_MODE", enable_commands=False)
                except:
                    pass
            
            if self.redis_manager and not getattr(self.redis_manager, 'is_stub', False):
                try:
                    self.redis_manager.safe_set("minilab:recovery:safe_mode", "true")
                    self.redis_manager.safe_set("minilab:boot:loop_detected", str(int(time.time())))
                except:
                    pass
            
            print("⚠️ System entered safe mode due to boot loop")
            
        except Exception as e:
            print(f"❌ Boot loop handling failed: {e}")
    
    def run(self):
        """Esecuzione principale del sistema"""
        logger.info("[MainService] 🚀 === AVVIO MINILAB MAIN SERVICE STANDALONE V5.3 - SYSTEMCOORDINATOR ===")
        
        self.is_running = True
        
        # Pre-startup health check
        self._perform_startup_health_check()
        
        # Verifica connessione Redis
        redis_ok = self._check_redis_connection()
        
        # Setup signal handlers
        self._setup_signal_handlers()
        
        # Setup directory
        self._setup_directories()
        
        # Avvia command handler
        self._start_command_handler()
        
        # Determina stato sistema
        current_status = self._get_current_system_status()
        logger.info(f"[MainService] 🔢 Sistema avviato, stato: {current_status}")
        
        try:
            # CORRETTO v5.3: Orchestrazione sistema con SystemCoordinator Integration
            print("🎯 Avvio orchestrazione sistema v5.3 - Main Driver Mode...")
            
            if self.coordinator_available:
                print("🎯 SystemCoordinator disponibile come Monitor/Supervisor")
                # Il main controlla, coordinator monitora
                self._run_main_driver_coordination_with_monitoring(current_status)
            else:
                print("📢 Modalità standalone senza coordinator - cicli automatici v5.3")
                self._run_standalone_coordination_with_recovery(current_status)
            
        except KeyboardInterrupt:
            logger.info("[MainService] ⚠️ Interruzione manuale rilevata")
        except Exception as e:
            logger.info(f"[MainService] 💥 ERRORE NEL MAIN: {e}")
            import traceback
            print(f"📋 Traceback: {traceback.format_exc()}")
            
            # Recovery error handling
            if self.recovery_initialized and self.recovery_manager:
                try:
                    self.recovery_manager.handle_error(e, "main_service")
                except Exception as recovery_error:
                    print(f"⚠️ Recovery error handling failed: {recovery_error}")
        finally:
            self._cleanup_and_shutdown()
    
    def _perform_startup_health_check(self):
        """Pre-startup health check"""
        if not self.recovery_initialized or not self.system_recovery:
            return
            
        try:
            print("🏥 Performing startup health check...")
            
            health_score = self.system_recovery.get_system_health_score()
            print(f"📊 System Health: {health_score['overall_score']}/100 ({health_score['health_level']})")
            
            logger.info(f"[MainService] 🏥 Startup Health: {health_score['overall_score']}/100")
            
            if health_score["overall_score"] < 60:
                print("⚠️ Poor system health detected - attempting recovery...")
                recovery_result = self.system_recovery.attempt_system_recovery()
                
                if recovery_result.get("overall_success", False):
                    print("✅ Startup recovery successful")
                    logger.info("[MainService] ✅ Startup recovery completed successfully")
                else:
                    print("❌ Startup recovery failed")
                    logger.warning("[MainService] ❌ Startup recovery failed")
            
        except Exception as e:
            print(f"⚠️ Startup health check failed: {e}")
    
    def _check_redis_connection(self) -> bool:
        """Verifica connessione Redis"""
        try:
            redis_mgr = self.redis_manager
            
            if hasattr(redis_mgr, 'ping') and not getattr(redis_mgr, 'is_stub', False):
                if redis_mgr.ping():
                    logger.info("[MainService] ✅ Connessione Redis OK")
                    return True
                else:
                    logger.info("[MainService] ❌ Redis non raggiungibile")
                    if self.recovery_initialized and self.recovery_manager:
                        try:
                            recovery_success = self.recovery_manager.handle_error(
                                Exception("Redis connection failed"), "redis"
                            )
                            if recovery_success:
                                logger.info("[MainService] 🔧 Redis recovery attempted")
                                return redis_mgr.ping()
                        except:
                            pass
                    return False
            else:
                print("⚠️ Redis manager è uno stub")
                return False
        except Exception as e:
            logger.info(f"[MainService] ❌ Errore Redis: {e}")
            if self.recovery_initialized and self.recovery_manager:
                try:
                    self.recovery_manager.handle_error(e, "redis")
                except:
                    pass
            return False
    
    def _setup_signal_handlers(self):
        """Setup gestori segnali"""
        def shutdown_callback():
            logger.info("[MainService] 🛑 Shutdown richiesto")
            self._emergency_shutdown()
        
        def emergency_callback():
            logger.info("[MainService] 🚨 Emergency shutdown richiesto")
            self._recovery_emergency_shutdown("Signal handler emergency")
        
        try:
            setup_signal_handlers(shutdown_callback, emergency_callback)
        except Exception as e:
            print(f"⚠️ Signal handlers non disponibili: {e}")
    
    def _setup_directories(self):
        """Setup directory necessarie"""
        try:
            responses_dir = Path("/home/falco/Minilab_28072025/data/commands")
            responses_dir.mkdir(parents=True, exist_ok=True)
            logger.info(f"[MainService] 📁 Directory comandi: {responses_dir}")
            
            exp1_dir = Path("/home/falco/Minilab_28072025/data/EXP1")
            exp2_dir = Path("/home/falco/Minilab_28072025/data/EXP2")
            exp1_dir.mkdir(parents=True, exist_ok=True)
            exp2_dir.mkdir(parents=True, exist_ok=True)
            logger.info(f"[MainService] 📁 Directory foto: {exp1_dir}, {exp2_dir}")
            
        except Exception as e:
            print(f"⚠️ Errore setup directory: {e}")
    
    def _start_command_handler(self):
        """Avvia command handler"""
        try:
            cmd_handler = self.command_handler
            
            if hasattr(cmd_handler, 'start') and not getattr(cmd_handler, 'is_stub', False):
                if not self.disable_commands:
                    cmd_handler.start()
                    logger.info("[MainService] 🎛️ Sistema comandi avviato")
                else:
                    logger.info("[MainService] 🎛️ Sistema comandi DISABILITATO (modalità autonoma)")
            else:
                print("⚠️ Command handler è uno stub")
        except Exception as e:
            print(f"⚠️ Command handler non disponibile: {e}")
            if self.recovery_initialized and self.recovery_manager:
                try:
                    self.recovery_manager.handle_error(e, "command_handler")
                except:
                    pass
    
    def _get_current_system_status(self) -> str:
        """Ottiene stato sistema"""
        try:
            redis_mgr = self.redis_manager
            
            if hasattr(redis_mgr, 'safe_get') and not getattr(redis_mgr, 'is_stub', False):
                return redis_mgr.safe_get("minilab:Status_Exp") or "idle"
        except:
            pass
        return "standalone"
    
    # =========================================================================
    # NUOVO v5.3: MAIN DRIVER COORDINATION CON SYSTEMCOORDINATOR MONITORING
    # =========================================================================
    
    def _run_main_driver_coordination_with_monitoring(self, initial_status):
        """NUOVO v5.3: Main driver coordination con SystemCoordinator come monitor/supervisor"""
        print("🎯 === MAIN DRIVER COORDINATION v5.3 CON MONITORING ===")
        print(f"   📊 Stato iniziale: {initial_status}")
        print(f"   🔧 Coordinator come Monitor/Supervisor")
        print(f"   📊 Statistics disponibili: {self.stats_initialized}")
        print(f"   ⚠️ Comandi disabilitati: {self.disable_commands}")
        
        coordinator = self.system_coordinator
        
        try:
            # 1. AVVIA SERVIZI DI MONITORING
            print("📊 Avvio servizi monitoring...")
            
            # Avvia health monitoring continuo
            health_monitoring_started = coordinator.start_health_monitoring(interval=90)  # Ogni 90 secondi
            if health_monitoring_started:
                print("✅ Health monitoring continuo avviato")
            else:
                print("⚠️ Health monitoring non disponibile")
            
            # 2. CONTROLLO SALUTE SISTEMA INIZIALE
            print("🏥 Controllo salute sistema iniziale...")
            health_info = coordinator.get_system_health()
            print(f"   🏥 Health Score: {health_info['health_score']}/100 ({health_info['overall_health']})")
            
            # Se salute critica, prova recovery
            if health_info['health_score'] < 50:
                print("🔧 Salute critica rilevata - tentativo recovery...")
                recovery_result = coordinator.attempt_system_recovery("initial_health")
                if recovery_result['success']:
                    print("✅ Recovery iniziale completato")
                    # Ricontrolla health dopo recovery
                    health_info = coordinator.get_system_health()
                    print(f"   🏥 Health dopo recovery: {health_info['health_score']}/100")
                else:
                    print("❌ Recovery iniziale fallito")
            
            # NUOVO: 2.5. TRIGGER INIZIALIZZAZIONE SISTEMA SE NECESSARIO
            print("🔧 Controllo stato inizializzazione sistema...")
            if self._should_trigger_initialization(initial_status):
                print("🚀 Avvio inizializzazione automatica del sistema...")
                initialization_success = self._trigger_system_initialization()
                if initialization_success:
                    print("✅ Inizializzazione sistema completata")
                    # Ricontrolla health dopo inizializzazione
                    health_info = coordinator.get_system_health()
                    print(f"   🏥 Health dopo inizializzazione: {health_info['health_score']}/100")
                else:
                    print("⚠️ Inizializzazione sistema fallita o parziale")
            
            # 3. CONTROLLO HARDWARE PER DECISIONE MODALITÀ
            print("🔧 Controllo hardware per decisione modalità...")
            hardware_status = coordinator.get_hardware_status()
            print(f"   🔧 Hardware Score: {hardware_status['hardware_score']}/100")
            print(f"   📷 Camere: {hardware_status['cameras_count']} funzionanti")
            print(f"   💡 LED: {'✅' if hardware_status['led_ready'] else '❌'}")
            print(f"   🎯 Overall Ready: {'✅' if hardware_status['overall_ready'] else '❌'}")
            
            # 4. DECISIONE MODALITÀ OPERATIVA (IL MAIN DECIDE!)
            if hardware_status['overall_ready'] and health_info['health_score'] >= 60:
                print("🚀 Condizioni OK: AVVIO MODALITÀ CICLI AUTOMATICI CON MONITORING")
                
                # Avvia experiment monitoring
                experiment_config = {
                    "numero_cicli_totali": 9999,  # Cicli continui
                    "intervallo_ciclo_secondi": 60,
                    "mode": "continuous"
                }
                
                experiment_monitoring_started = coordinator.start_experiment_monitoring(experiment_config)
                if experiment_monitoring_started:
                    print("✅ Experiment monitoring avviato")
                
                # IL MAIN esegue i cicli, coordinator monitora
                self._run_automatic_photo_cycles_with_monitoring(coordinator, experiment_config)
                
            else:
                print("📡 Hardware non ottimale o salute degradata: MODALITÀ ATTESA COMANDI CON MONITORING")
                
                # Raccomandazioni
                if not hardware_status['overall_ready']:
                    print("   ⚠️ Hardware incompleto - verificare camere e LED")
                if health_info['health_score'] < 60:
                    print("   ⚠️ Salute sistema degradata - considerare recovery")
                
                # IL MAIN attende comandi, coordinator monitora
                self._run_idle_coordination_with_monitoring(coordinator)
            
        except Exception as e:
            print(f"❌ Errore coordinamento con monitoring: {e}")
            logger.error(f"Main driver coordination error: {e}")
            
            # Fallback a modalità base
            print("🔄 Fallback a modalità standalone base...")
            self._run_standalone_coordination_with_recovery(initial_status)
        
        finally:
            # Cleanup monitoring
            try:
                coordinator.stop_health_monitoring()
                coordinator.stop_experiment_monitoring()
                print("📊 Monitoring services stopped")
            except:
                pass
    
    def _should_trigger_initialization(self, current_status: str) -> bool:
        """Determina se dovrebbe triggerare l'inizializzazione automatica"""
        try:
            # Trigger inizializzazione se:
            # 1. Sistema in stato idle/standalone
            # 2. Nessuna inizializzazione precedente in Redis
            # 3. SystemInitializer disponibile
            
            if current_status not in ['idle', 'standalone']:
                logger.debug(f"Skip initialization - status: {current_status}")
                return False
            
            if not self.system_initializer or getattr(self.system_initializer, 'is_stub', False):
                logger.debug("Skip initialization - SystemInitializer not available")
                return False
            
            # Verifica se già inizializzato verificando stato in Redis
            if self.redis_manager and not getattr(self.redis_manager, 'is_stub', False):
                try:
                    init_status = self.redis_manager.safe_get("minilab:system:initialization_status")
                    if init_status == "completed":
                        logger.debug("Skip initialization - already completed")
                        return False
                    
                    # Verifica se c'è stata una inizializzazione recente (< 1 ora)
                    last_init = self.redis_manager.safe_get("minilab:system:last_initialization")
                    if last_init:
                        try:
                            last_init_time = int(last_init)
                            if (time.time() - last_init_time) < 3600:  # 1 ora
                                logger.debug("Skip initialization - recent initialization found")
                                return False
                        except:
                            pass
                            
                except Exception as e:
                    logger.debug(f"Redis check error for initialization: {e}")
            
            logger.info("✅ Sistema necessita inizializzazione automatica")
            return True
            
        except Exception as e:
            logger.debug(f"Error checking initialization trigger: {e}")
            return False
    
    def _trigger_system_initialization(self) -> bool:
        """Triggera l'inizializzazione del sistema"""
        try:
            if not self.system_initializer or getattr(self.system_initializer, 'is_stub', False):
                logger.warning("SystemInitializer not available")
                return False
            
            logger.info("🚀 Avvio inizializzazione automatica sistema...")
            
            # Mark initialization start in Redis
            if self.redis_manager and not getattr(self.redis_manager, 'is_stub', False):
                self.redis_manager.safe_set("minilab:system:initialization_status", "running")
                self.redis_manager.safe_set("minilab:system:last_initialization", str(int(time.time())))
            
            # Call SystemInitializer
            if hasattr(self.system_initializer, 'initialize_system'):
                try:
                    # CORRETTO: SystemInitializer restituisce tupla (success, result), non dict
                    try:
                        # Prova con parametri
                        result = self.system_initializer.initialize_system(
                            skip_manual_steps=True,
                            auto_mode=True
                        )
                    except TypeError:
                        # Fallback senza parametri
                        result = self.system_initializer.initialize_system()
                    
                    # CORRETTO: gestione tupla vs dict
                    if isinstance(result, tuple):
                        # Tupla: (success, result_data)
                        success, result_data = result
                        logger.info(f"SystemInitializer returned tuple: success={success}")
                    elif isinstance(result, dict):
                        # Dict: {"success": bool, ...}
                        success = result.get('success', False)
                        result_data = result
                        logger.info(f"SystemInitializer returned dict: success={success}")
                    else:
                        # Booleano semplice o altro
                        success = bool(result)
                        result_data = {"success": success}
                        logger.info(f"SystemInitializer returned: {type(result)} = {result}")
                    
                    if success:
                        logger.info("✅ Inizializzazione sistema completata con successo")
                        
                        # Mark completion in Redis
                        if self.redis_manager and not getattr(self.redis_manager, 'is_stub', False):
                            self.redis_manager.safe_set("minilab:system:initialization_status", "completed")
                            self.redis_manager.safe_set("minilab:system:last_successful_init", str(int(time.time())))
                        
                        # NUOVO: Controlla se sistema è andato in emergency dopo inizializzazione
                        time.sleep(1)  # Breve pausa per stabilizzare
                        current_phase = self._get_current_phase()
                        if current_phase == "emergency":
                            logger.warning("⚠️ Sistema in emergency state dopo inizializzazione - tentativo recovery")
                            self._handle_post_initialization_emergency()
                        
                        return True
                    else:
                        logger.warning("⚠️ Inizializzazione sistema fallita o parziale")
                        
                        # Mark partial completion
                        if self.redis_manager and not getattr(self.redis_manager, 'is_stub', False):
                            self.redis_manager.safe_set("minilab:system:initialization_status", "partial")
                        
                        return False
                
                except Exception as call_error:
                    logger.error(f"Errore chiamata SystemInitializer: {call_error}")
                    return False
            
            elif hasattr(self.system_initializer, 'run_initialization'):
                # Alternative method name
                result = self.system_initializer.run_initialization()
                # Handle same way as above
                if isinstance(result, tuple):
                    success, _ = result
                elif isinstance(result, dict):
                    success = result.get('success', False)
                else:
                    success = bool(result)
                return success
            
            else:
                logger.warning("SystemInitializer has no known initialization method")
                return False
                
        except Exception as e:
            logger.error(f"Errore durante inizializzazione sistema: {e}")
            
            # Mark error in Redis
            if self.redis_manager and not getattr(self.redis_manager, 'is_stub', False):
                self.redis_manager.safe_set("minilab:system:initialization_status", "error")
                self.redis_manager.safe_set("minilab:system:initialization_error", str(e))
            
            return False
    
    def _get_current_phase(self) -> str:
        """Ottiene la fase corrente del sistema"""
        try:
            if self.phase_manager and hasattr(self.phase_manager, 'get_current_phase') and not getattr(self.phase_manager, 'is_stub', False):
                return self.phase_manager.get_current_phase()
        except Exception as e:
            logger.debug(f"Error getting current phase: {e}")
        return "unknown"
    
    def _handle_post_initialization_emergency(self):
        """Gestisce emergency state dopo inizializzazione"""
        try:
            logger.warning("🚨 Gestione emergency post-inizializzazione...")
            
            # Prova a resettare da emergency a idle
            if self.phase_manager and hasattr(self.phase_manager, 'set_system_phase'):
                try:
                    logger.info("🔄 Tentativo reset da emergency a idle...")
                    self.phase_manager.set_system_phase("idle", enable_commands=True)
                    
                    # Attendi stabilizzazione
                    time.sleep(2)
                    
                    current_phase = self._get_current_phase()
                    if current_phase != "emergency":
                        logger.info(f"✅ Fase resettata con successo: {current_phase}")
                        
                        # Update Redis
                        if self.redis_manager:
                            self.redis_manager.safe_set("minilab:system:post_init_recovery", "success")
                    else:
                        logger.warning("⚠️ Sistema ancora in emergency - necessario intervento manuale")
                        
                except Exception as reset_error:
                    logger.error(f"Errore reset emergency: {reset_error}")
            
            # Se coordinator disponibile, prova recovery
            if self.coordinator_available:
                try:
                    logger.info("🔧 Tentativo recovery via SystemCoordinator...")
                    recovery_result = self.system_coordinator.attempt_system_recovery("post_initialization")
                    if recovery_result.get('success', False):
                        logger.info("✅ Recovery post-inizializzazione riuscito")
                    else:
                        logger.warning("⚠️ Recovery post-inizializzazione fallito")
                except Exception as recovery_error:
                    logger.error(f"Errore recovery post-inizializzazione: {recovery_error}")
        
        except Exception as e:
            logger.error(f"Errore gestione emergency post-inizializzazione: {e}")
    
    def _run_automatic_photo_cycles_with_monitoring(self, coordinator, experiment_config):
        """NUOVO v5.3: Cicli automatici con monitoring coordinator"""
        try:
            # Import runtime per evitare circular dependencies
            if not get_photo_acquisition or not get_photo_cycle_manager:
                print("❌ Moduli foto non disponibili per cicli automatici")
                return self._run_idle_coordination_with_monitoring(coordinator)
            
            photo_system = get_photo_acquisition()
            cycle_manager = get_photo_cycle_manager()
            
            # Configurazione cicli - PERCORSI CORRETTI
            config = {
                "foto_exp1_dir": "/home/falco/Minilab_28072025/data/EXP1",  # BLU
                "foto_exp2_dir": "/home/falco/Minilab_28072025/data/EXP2"   # ROSSO
            }
            
            # Crea directory se non esistono
            os.makedirs(config["foto_exp1_dir"], exist_ok=True)
            os.makedirs(config["foto_exp2_dir"], exist_ok=True)
            
            # Setup StatisticsManager per esperimento
            cycle_number = 1
            start_time = int(time.time())
            
            # Initialize Statistics Manager se disponibile
            stats_manager = None
            if self.stats_initialized and self.statistics_manager:
                try:
                    stats_manager = self.statistics_manager
                    stats_manager.initialize_metrics(
                        tempo_iniziale_assoluto=start_time,
                        numero_cicli_totali=experiment_config["numero_cicli_totali"],
                        intervallo_ciclo_secondi=experiment_config["intervallo_ciclo_secondi"],
                        tempo_prossimo_ciclo=start_time
                    )
                    logger.info("📊 Statistics Manager inizializzato per cicli automatici")
                    print("📊 Tracking statistiche abilitato")
                except Exception as e:
                    logger.warning(f"⚠️ Statistics Manager initialization failed: {e}")
                    stats_manager = None
                    print("⚠️ Tracking statistiche disabilitato")
            else:
                print("⚠️ Statistics Manager non disponibile")
            
            logger.info("Avvio cicli foto automatici continui con monitoring...")
            print("📸 === CICLI FOTO AUTOMATICI ATTIVI v5.3 + MONITORING ===")
            print("💡 Usa Ctrl+C per fermare")
            print(f"📁 Directory foto: EXP1 (blu), EXP2 (rosso)")
            if stats_manager:
                print("📊 Statistiche attive")
            print("🔍 Monitoring coordinator attivo")
            
            while self.is_running:
                print(f"\n--- CICLO {cycle_number:03d} CON MONITORING ---")
                
                # Check health prima del ciclo
                if cycle_number % 5 == 0:  # Ogni 5 cicli
                    health_info = coordinator.get_system_health()
                    if health_info['health_score'] < 40:
                        print(f"⚠️ Salute critica durante cicli: {health_info['health_score']}/100")
                        print("🔧 Tentativo recovery durante esperimento...")
                        recovery_result = coordinator.attempt_system_recovery("during_experiment")
                        if not recovery_result['success']:
                            print("❌ Recovery fallito - interruzione cicli per sicurezza")
                            break
                
                # Timing per statistics
                timing_info = {}
                tempo_inizio_ciclo = int(time.time())
                
                if stats_manager:
                    try:
                        timing_info = stats_manager.calculate_cycle_timing(
                            ciclo_corrente=cycle_number,
                            tempo_inizio_ciclo=tempo_inizio_ciclo
                        )
                        
                        stats_manager.log_cycle_start(
                            ciclo_corrente=cycle_number,
                            numero_cicli_totali=experiment_config["numero_cicli_totali"],
                            tempo_inizio_ciclo=tempo_inizio_ciclo,
                            timing_info=timing_info
                        )
                    except Exception as e:
                        logger.debug(f"Statistics timing calculation error: {e}")
                
                # Parametri ciclo con statistics se supportato
                cycle_params = {
                    "config": config,
                    "foto_system": photo_system,
                    "cycle_number": cycle_number,
                    "elapsed": int(time.time() - start_time),
                    "cycle_start_real_time": start_time,
                    "photo_name_prefix": f"auto_cycle_{cycle_number:03d}"
                }
                
                # Add statistics manager se supportato
                if stats_manager and hasattr(cycle_manager, 'execute_photo_cycle_with_recovery'):
                    try:
                        sig = inspect.signature(cycle_manager.execute_photo_cycle_with_recovery)
                        if 'statistics_manager' in sig.parameters:
                            cycle_params["statistics_manager"] = stats_manager
                            logger.debug("📊 Passing StatisticsManager to photo_cycle_manager")
                    except Exception as e:
                        logger.debug(f"Could not inspect photo_cycle_manager signature: {e}")
                
                # ESEGUI CICLO FOTO
                success = cycle_manager.execute_photo_cycle_with_recovery(**cycle_params)
                
                tempo_fine_ciclo = int(time.time())
                duration = tempo_fine_ciclo - tempo_inizio_ciclo
                
                # REGISTRA COMPLETAMENTO NEL COORDINATOR
                coordinator.register_cycle_completion(
                    cycle_number=cycle_number,
                    success=success,
                    duration=duration,
                    details={"config": config, "timing_info": timing_info}
                )
                
                # Update statistics
                if stats_manager:
                    try:
                        stats_manager.update_cycle_completion(
                            ciclo_corrente=cycle_number,
                            numero_cicli_totali=experiment_config["numero_cicli_totali"],
                            tempo_inizio_ciclo=tempo_inizio_ciclo,
                            tempo_fine_ciclo=tempo_fine_ciclo
                        )
                        
                        stats_manager.save_recovery_state(
                            ciclo_corrente=cycle_number,
                            tempo_fine_ciclo=tempo_fine_ciclo
                        )
                        
                        # Log performance ogni 10 cicli
                        if cycle_number % 10 == 0:
                            current_stats = stats_manager.calculate_detailed_statistics(
                                tempo_finale=tempo_fine_ciclo,
                                numero_cicli_totali=cycle_number
                            )
                            performance = stats_manager.evaluate_performance(current_stats)
                            logger.info(f"📊 Performance after {cycle_number} cycles: {performance}")
                            print(f"📊 Performance: {performance}")
                            
                    except Exception as e:
                        logger.debug(f"Statistics update error: {e}")
                
                if success:
                    print(f"✅ Ciclo {cycle_number} COMPLETATO")
                    logger.info(f"Ciclo {cycle_number} completato con successo")
                else:
                    print(f"❌ Ciclo {cycle_number} FALLITO")
                    logger.warning(f"Ciclo {cycle_number} fallito")
                
                cycle_number += 1
                
                # Smart wait con monitoring
                wait_time = 60  # Default wait
                if stats_manager:
                    try:
                        next_cycle_time = stats_manager.metrics.tempo_prossimo_ciclo
                        current_time = int(time.time())
                        wait_time = max(0, next_cycle_time - current_time)
                        if wait_time > 120:
                            wait_time = 60
                    except Exception as e:
                        logger.debug(f"Statistics wait calculation error: {e}")
                
                # Pausa con controllo interruzione e health monitoring
                if wait_time > 0:
                    print(f"⏳ Attesa {wait_time}s prima del prossimo ciclo... (monitoring attivo)")
                    for i in range(wait_time):
                        if not self.is_running:
                            break
                        time.sleep(1)
                        
                        # Mini health check durante attesa (ogni 30s)
                        if i > 0 and i % 30 == 0:
                            health = coordinator.get_system_health()
                            if health['health_score'] < 30:
                                print(f"🚨 Salute critica durante attesa: {health['health_score']}/100")
                                self.is_running = False
                                break
                else:
                    print("⏳ Nessuna attesa - ciclo successivo immediato")
        
        except KeyboardInterrupt:
            print("\n⚠️ Interruzione manuale - generazione report finale...")
            self._generate_final_statistics_report(cycle_number - 1, start_time)
        except Exception as e:
            logger.error(f"Errore cicli automatici con monitoring: {e}")
            print(f"❌ Errore cicli automatici: {e}")
            self._generate_final_statistics_report(cycle_number - 1, start_time)
            # Fallback a modalità attesa
            self._run_idle_coordination_with_monitoring(coordinator)
    
    def _run_idle_coordination_with_monitoring(self, coordinator):
        """NUOVO v5.3: Modalità attesa con monitoring coordinator"""
        try:
            print("📡 === SISTEMA IN ATTESA COMANDI CON MONITORING ===")
            print("💡 Usa Ctrl+C per terminare")
            print("🔍 Monitoring coordinator attivo")
            
            check_counter = 0
            last_status_report = 0
            status_report_interval = 300  # 5 minuti
            
            while self.is_running:
                time.sleep(1)
                check_counter += 1
                
                # Status report periodico con coordinator
                current_time = time.time()
                if (current_time - last_status_report) > status_report_interval:
                    try:
                        # Get comprehensive status da coordinator
                        health_info = coordinator.get_system_health()
                        hardware_info = coordinator.get_hardware_status()
                        
                        print(f"🔍 Status Report:")
                        print(f"   🏥 Health: {health_info['health_score']}/100 ({health_info['overall_health']})")
                        print(f"   🔧 Hardware: {hardware_info['hardware_score']}/100 (Ready: {hardware_info['overall_ready']})")
                        print(f"   📊 Monitoring attivo: Health={coordinator.health_monitoring_active}")
                        
                        # Se hardware diventa ready, suggerisci cicli automatici
                        if hardware_info['overall_ready'] and health_info['health_score'] >= 70:
                            print("💡 Suggerimento: Hardware e salute OK - considerare cicli automatici")
                        
                        last_status_report = current_time
                        
                    except Exception as e:
                        logger.debug(f"Status report error: {e}")
                
                # Verifica stato sistema ogni 10 secondi
                if check_counter % 10 == 0:
                    try:
                        phase_mgr = self.phase_manager
                        
                        if hasattr(phase_mgr, 'get_current_phase') and not getattr(phase_mgr, 'is_stub', False):
                            current_phase = phase_mgr.get_current_phase()
                            if current_phase in ['emergency', 'terminated']:
                                print(f"🛑 Fase {current_phase} rilevata - terminazione")
                                break
                    except Exception as e:
                        # Recovery for phase manager errors via coordinator
                        if coordinator.recovery_initialized:
                            try:
                                coordinator.attempt_system_recovery("phase_manager_error")
                            except:
                                pass
                
                # Heartbeat ogni 60 secondi con coordinator status
                if check_counter % 60 == 0:
                    try:
                        monitor_status = coordinator.get_monitor_status()
                        active_threads = monitor_status.get('threads', {}).get('active_monitoring_threads', 0)
                        
                        uptime_msg = f"💗 Sistema attivo - uptime: {check_counter}s"
                        uptime_msg += f" (Monitor threads: {active_threads})"
                        if coordinator.recovery_initialized:
                            uptime_msg += " (Recovery attivo)"
                        if self.stats_initialized:
                            uptime_msg += " (Stats disponibili)"
                        print(uptime_msg)
                        
                    except Exception as e:
                        print(f"💗 Sistema attivo - uptime: {check_counter}s (monitoring error: {e})")
                    
                    # Update heartbeat in Redis
                    try:
                        if self.redis_manager and not getattr(self.redis_manager, 'is_stub', False):
                            self.redis_manager.safe_set("minilab:main:heartbeat", str(int(time.time())))
                    except:
                        pass
        
        except KeyboardInterrupt:
            print("⚠️ Interruzione manuale")
        except Exception as e:
            print(f"❌ Errore coordinamento attesa con monitoring: {e}")
            logger.error(f"Idle coordination with monitoring error: {e}")
            # Recovery tramite coordinator
            if coordinator.recovery_initialized:
                try:
                    coordinator.attempt_system_recovery("idle_coordination_error")
                except:
                    pass
        finally:
            self.is_running = False
    
    # =========================================================================
    # FALLBACK: METODI STANDALONE ORIGINALI (mantenuti per compatibilità)
    # =========================================================================
    
    def _hardware_ready_for_cycles(self) -> bool:
        """Verifica se hardware è pronto per cicli automatici - CORRETTO: Legge da Redis"""
        try:
            redis_mgr = self.redis_manager
            
            if not redis_mgr or getattr(redis_mgr, 'is_stub', False):
                logger.debug("Redis manager non disponibile")
                return False
            
            # Verifica stato camere da Redis
            cameras_ok = 0
            
            try:
                camera_keys = []
                
                # Cerca camere configurate
                try:
                    if hasattr(redis_mgr, 'client') and hasattr(redis_mgr.client, 'scan_iter'):
                        camera_keys = list(redis_mgr.client.scan_iter(match="minilab:hardware:Cameras:*:Connected"))
                except:
                    pass
                
                # Fallback - controlla camere standard (1, 2)
                if not camera_keys:
                    for cam_id in ['1', '2']:
                        connected_key = f"minilab:hardware:Cameras:{cam_id}:Connected"
                        if redis_mgr.safe_get(connected_key):
                            camera_keys.append(connected_key)
                
                # Conta camere connesse e funzionanti
                for key in camera_keys:
                    connected = redis_mgr.safe_get(key)
                    if connected and str(connected).lower() == 'true':
                        cam_id = key.split(':')[3] if ':' in key else "unknown"
                        status_key = f"minilab:hardware:Cameras:{cam_id}:Status"
                        status = redis_mgr.safe_get(status_key)
                        
                        # Considera funzionante se connessa
                        cameras_ok += 1
                        logger.debug(f"Camera {cam_id}: Connected={connected}, Status={status}")
                
                logger.info(f"Camere trovate funzionanti da Redis: {cameras_ok}")
                
            except Exception as e:
                logger.debug(f"Errore verifica camere da Redis: {e}")
                cameras_ok = 0
            
            # Verifica stato LED da Redis
            led_ok = False
            led_status = "unknown"
            
            try:
                led_status_key = "minilab:hardware:LedStrip:Status"
                led_service_key = "minilab:hardware:LedStrip:ServiceActive"
                
                led_status = redis_mgr.safe_get(led_status_key) or "unknown"
                led_service = redis_mgr.safe_get(led_service_key) or "false"
                
                led_ok = (led_status.lower() not in ['error', 'failed'] and 
                         led_service.lower() == 'true')
                
                logger.debug(f"LED strip: Status={led_status}, ServiceActive={led_service}")
                
            except Exception as e:
                logger.debug(f"Errore verifica LED da Redis: {e}")
                led_ok = False
            
            # Criteri: almeno 1 camera + LED
            hardware_ready = cameras_ok >= 1 and led_ok
            
            logger.info(f"Hardware check da Redis: {cameras_ok} camere OK, LED: {led_status}")
            logger.info(f"Hardware ready for cycles: {hardware_ready}")
            
            return hardware_ready
            
        except Exception as e:
            logger.error(f"Errore controllo hardware da Redis: {e}")
            return False
    
    def _run_automatic_photo_cycles(self):
        """Esegue cicli foto automatici continui - VERSIONE ORIGINALE senza monitoring"""
        try:
            # Import runtime per evitare circular dependencies
            if not get_photo_acquisition or not get_photo_cycle_manager:
                print("❌ Moduli foto non disponibili per cicli automatici")
                return self._run_idle_coordination()
            
            photo_system = get_photo_acquisition()
            cycle_manager = get_photo_cycle_manager()
            
            # Configurazione cicli - PERCORSI CORRETTI
            config = {
                "foto_exp1_dir": "/home/falco/Minilab_28072025/data/EXP1",  # BLU
                "foto_exp2_dir": "/home/falco/Minilab_28072025/data/EXP2"   # ROSSO
            }
            
            # Crea directory se non esistono
            os.makedirs(config["foto_exp1_dir"], exist_ok=True)
            os.makedirs(config["foto_exp2_dir"], exist_ok=True)
            
            # Setup StatisticsManager per esperimento
            experiment_config = {
                "numero_cicli_totali": 9999,  # Cicli continui
                "intervallo_ciclo_secondi": 60,  # 60 secondi tra cicli
                "mode": "continuous"
            }
            
            cycle_number = 1
            start_time = int(time.time())
            
            # Initialize Statistics Manager
            stats_manager = None
            if self.stats_initialized and self.statistics_manager:
                try:
                    stats_manager = self.statistics_manager
                    stats_manager.initialize_metrics(
                        tempo_iniziale_assoluto=start_time,
                        numero_cicli_totali=experiment_config["numero_cicli_totali"],
                        intervallo_ciclo_secondi=experiment_config["intervallo_ciclo_secondi"],
                        tempo_prossimo_ciclo=start_time
                    )
                    logger.info("📊 Statistics Manager inizializzato per cicli automatici")
                    print("📊 Tracking statistiche abilitato")
                except Exception as e:
                    logger.warning(f"⚠️ Statistics Manager initialization failed: {e}")
                    stats_manager = None
                    print("⚠️ Tracking statistiche disabilitato")
            else:
                print("⚠️ Statistics Manager non disponibile")
            
            logger.info("Avvio cicli foto automatici continui...")
            print("📸 === CICLI FOTO AUTOMATICI ATTIVI v5.3 ===")
            print("💡 Usa Ctrl+C per fermare")
            print(f"📁 Directory foto: EXP1 (blu), EXP2 (rosso)")
            if stats_manager:
                print("📊 Statistiche attive")
            
            while self.is_running:
                print(f"\n--- CICLO {cycle_number:03d} ---")
                
                # Calculate cycle timing se stats disponibili
                timing_info = {}
                tempo_inizio_ciclo = int(time.time())
                
                if stats_manager:
                    try:
                        timing_info = stats_manager.calculate_cycle_timing(
                            ciclo_corrente=cycle_number,
                            tempo_inizio_ciclo=tempo_inizio_ciclo
                        )
                        
                        stats_manager.log_cycle_start(
                            ciclo_corrente=cycle_number,
                            numero_cicli_totali=experiment_config["numero_cicli_totali"],
                            tempo_inizio_ciclo=tempo_inizio_ciclo,
                            timing_info=timing_info
                        )
                    except Exception as e:
                        logger.debug(f"Statistics timing calculation error: {e}")
                
                # Parametri ciclo
                cycle_params = {
                    "config": config,
                    "foto_system": photo_system,
                    "cycle_number": cycle_number,
                    "elapsed": int(time.time() - start_time),
                    "cycle_start_real_time": start_time,
                    "photo_name_prefix": f"auto_cycle_{cycle_number:03d}"
                }
                
                # Add statistics manager se supportato
                if stats_manager and hasattr(cycle_manager, 'execute_photo_cycle_with_recovery'):
                    try:
                        sig = inspect.signature(cycle_manager.execute_photo_cycle_with_recovery)
                        if 'statistics_manager' in sig.parameters:
                            cycle_params["statistics_manager"] = stats_manager
                            logger.debug("📊 Passing StatisticsManager to photo_cycle_manager")
                    except Exception as e:
                        logger.debug(f"Could not inspect photo_cycle_manager signature: {e}")
                
                # Execute photo cycle
                success = cycle_manager.execute_photo_cycle_with_recovery(**cycle_params)
                
                tempo_fine_ciclo = int(time.time())
                
                # Update statistics
                if stats_manager:
                    try:
                        stats_manager.update_cycle_completion(
                            ciclo_corrente=cycle_number,
                            numero_cicli_totali=experiment_config["numero_cicli_totali"],
                            tempo_inizio_ciclo=tempo_inizio_ciclo,
                            tempo_fine_ciclo=tempo_fine_ciclo
                        )
                        
                        stats_manager.save_recovery_state(
                            ciclo_corrente=cycle_number,
                            tempo_fine_ciclo=tempo_fine_ciclo
                        )
                        
                        # Log performance ogni 10 cicli
                        if cycle_number % 10 == 0:
                            current_stats = stats_manager.calculate_detailed_statistics(
                                tempo_finale=tempo_fine_ciclo,
                                numero_cicli_totali=cycle_number
                            )
                            performance = stats_manager.evaluate_performance(current_stats)
                            logger.info(f"📊 Performance after {cycle_number} cycles: {performance}")
                            print(f"📊 Performance: {performance}")
                            
                    except Exception as e:
                        logger.debug(f"Statistics update error: {e}")
                
                if success:
                    print(f"✅ Ciclo {cycle_number} COMPLETATO")
                    logger.info(f"Ciclo {cycle_number} completato con successo")
                else:
                    print(f"❌ Ciclo {cycle_number} FALLITO")
                    logger.warning(f"Ciclo {cycle_number} fallito")
                
                cycle_number += 1
                
                # Smart wait based on statistics
                wait_time = 60  # Default wait
                if stats_manager:
                    try:
                        next_cycle_time = stats_manager.metrics.tempo_prossimo_ciclo
                        current_time = int(time.time())
                        wait_time = max(0, next_cycle_time - current_time)
                        if wait_time > 120:  # Cap at 2 minutes
                            wait_time = 60
                    except Exception as e:
                        logger.debug(f"Statistics wait calculation error: {e}")
                
                # Pausa tra cicli con controllo interruzione
                if wait_time > 0:
                    print(f"⏳ Attesa {wait_time}s prima del prossimo ciclo...")
                    for i in range(wait_time):
                        if not self.is_running:
                            break
                        time.sleep(1)
                else:
                    print("⏳ Nessuna attesa - ciclo successivo immediato")
        
        except KeyboardInterrupt:
            print("\n⚠️ Interruzione manuale - generazione report finale...")
            self._generate_final_statistics_report(cycle_number - 1, start_time)
        except Exception as e:
            logger.error(f"Errore cicli automatici: {e}")
            print(f"❌ Errore cicli automatici: {e}")
            self._generate_final_statistics_report(cycle_number - 1, start_time)
            # Fallback a modalità attesa
            self._run_idle_coordination()
    
    def _generate_final_statistics_report(self, cicli_completati: int, start_time: int):
        """Genera report finale delle statistiche"""
        if not self.stats_initialized or not self.statistics_manager:
            return
        
        try:
            tempo_finale = int(time.time())
            
            # Calculate final detailed statistics
            final_stats = self.statistics_manager.calculate_detailed_statistics(
                tempo_finale=tempo_finale,
                numero_cicli_totali=cicli_completati
            )
            
            # Log detailed statistics
            self.statistics_manager.log_detailed_statistics(final_stats)
            
            # Log individual cycle details if not too many
            self.statistics_manager.log_individual_cycle_details(max_cycles_to_show=20)
            
            # Log final evaluation
            self.statistics_manager.log_final_evaluation(final_stats)
            
            # Save final statistics to Redis
            self.statistics_manager.save_final_statistics(final_stats)
            
            print("📊 === REPORT FINALE GENERATO ===")
            print(f"📊 Cicli completati: {cicli_completati}")
            print(f"📊 Durata totale: {tempo_finale - start_time}s")
            
            if 'durata_media_ciclo' in final_stats:
                print(f"📊 Durata media ciclo: {final_stats['durata_media_ciclo']:.2f}s")
            if 'efficienza_temporale' in final_stats:
                print(f"📊 Efficienza temporale: {final_stats['efficienza_temporale']:.1f}%")
            
            performance = self.statistics_manager.evaluate_performance(final_stats)
            print(f"📊 Valutazione finale: {performance}")
            
        except Exception as e:
            logger.error(f"Errore generazione report finale: {e}")
            print(f"❌ Errore generazione report finale: {e}")
    
    def _run_idle_coordination(self):
        """Coordinamento in modalità attesa - versione semplificata ORIGINALE"""
        try:
            print("📡 === SISTEMA IN ATTESA COMANDI ===")
            print("💡 Usa Ctrl+C per terminare")
            
            check_counter = 0
            last_health_check = 0
            health_check_interval = 300  # 5 minuti
            
            while self.is_running:
                time.sleep(1)
                check_counter += 1
                
                # Health monitoring durante attesa
                current_time = time.time()
                if (self.recovery_initialized and self.system_recovery and 
                    (current_time - last_health_check) > health_check_interval):
                    
                    try:
                        health_score = self.system_recovery.get_system_health_score()
                        if health_score["overall_score"] < 70:
                            print(f"🏥 Health check: {health_score['overall_score']}/100 ({health_score['health_level']})")
                            logger.info(f"[MainService] 🏥 Health: {health_score['overall_score']}/100")
                            
                            # Auto-recovery se molto basso
                            if health_score["overall_score"] < 50:
                                print("⚠️ Poor health - attempting auto-recovery...")
                                recovery_result = self.system_recovery.attempt_system_recovery()
                                if recovery_result.get("overall_success", False):
                                    print("✅ Auto-recovery successful")
                        
                        last_health_check = current_time
                        
                    except Exception as e:
                        print(f"⚠️ Health check failed: {e}")
                
                # Verifica stato ogni 10 secondi
                if check_counter % 10 == 0:
                    try:
                        phase_mgr = self.phase_manager
                        
                        if hasattr(phase_mgr, 'get_current_phase') and not getattr(phase_mgr, 'is_stub', False):
                            current_phase = phase_mgr.get_current_phase()
                            if current_phase in ['emergency', 'terminated']:
                                print(f"🛑 Fase {current_phase} rilevata - terminazione")
                                break
                    except Exception as e:
                        if self.recovery_initialized and self.recovery_manager:
                            try:
                                self.recovery_manager.handle_error(e, "phase_manager")
                            except:
                                pass
                
                # Heartbeat ogni 30 secondi
                if check_counter % 30 == 0:
                    uptime_msg = f"💗 Sistema attivo - uptime: {check_counter}s"
                    if self.recovery_initialized:
                        uptime_msg += " (Recovery attivo)"
                    if self.stats_initialized:
                        uptime_msg += " (Stats disponibili)"
                    print(uptime_msg)
                    
                    # Update heartbeat in Redis
                    try:
                        if self.redis_manager and not getattr(self.redis_manager, 'is_stub', False):
                            self.redis_manager.safe_set("minilab:main:heartbeat", str(int(time.time())))
                    except:
                        pass
        
        except KeyboardInterrupt:
            print("⚠️ Interruzione manuale")
        except Exception as e:
            print(f"❌ Errore coordinamento attesa: {e}")
            if self.recovery_initialized and self.recovery_manager:
                try:
                    self.recovery_manager.handle_error(e, "idle_coordination")
                except:
                    pass
        finally:
            self.is_running = False
    
    def _run_standalone_coordination_with_recovery(self, initial_status):
        """Coordinamento semplificato standalone con recovery - VERSIONE ORIGINALE"""
        print("🎯 === COORDINAMENTO STANDALONE V5.3 CON AUTO CYCLES + STATISTICS ===")
        print(f"   📊 Stato iniziale: {initial_status}")
        print(f"   🔧 Recovery disponibile: {self.recovery_initialized}")
        print(f"   📊 Statistics disponibili: {self.stats_initialized}")
        print(f"   ⚠️ Comandi disabilitati: {self.disable_commands}")
        
        # Controlla hardware e decide modalità 
        print("🔍 Controllo hardware per modalità operativa...")
        
        if self._hardware_ready_for_cycles():
            print("✅ Hardware verificato OK: camere + LED funzionanti")
            print("🚀 Avvio modalità CICLI AUTOMATICI CON STATISTICS")
            self._run_automatic_photo_cycles()
        else:
            print("⚠️ Hardware non completo o non verificato")
            print("📡 Avvio modalità ATTESA COMANDI")
            self._run_idle_coordination()
    
    def _emergency_shutdown(self):
        """Shutdown di emergenza"""
        logger.info("[MainService] 🚨 === SPEGNIMENTO DI EMERGENZA ===")
        self.is_running = False
        
        # Generate emergency statistics report
        if self.stats_initialized and self.statistics_manager:
            try:
                print("📊 Generazione report di emergenza...")
                cicli_completati = self.statistics_manager.metrics.cicli_completati
                start_time = self.statistics_manager.metrics.tempo_iniziale_assoluto
                self._generate_final_statistics_report(cicli_completati, start_time)
            except Exception as e:
                logger.debug(f"Emergency statistics report failed: {e}")
        
        try:
            cmd_handler = self.command_handler
            if hasattr(cmd_handler, 'stop'):
                cmd_handler.stop()
        except:
            pass
        
        try:
            led_ctrl = self.led_controller
            if hasattr(led_ctrl, 'emergency_shutdown'):
                led_ctrl.emergency_shutdown()
        except:
            pass
        
        try:
            phase_mgr = self.phase_manager
            if hasattr(phase_mgr, 'set_system_phase'):
                phase_mgr.set_system_phase(SystemPhase.EMERGENCY, enable_commands=False)
        except:
            pass
    
    def _recovery_emergency_shutdown(self, reason: str):
        """Emergency shutdown callbacks integrato con recovery"""
        logger.critical(f"[MainService] 🚨 === RECOVERY EMERGENCY SHUTDOWN ===")
        logger.critical(f"[MainService] 🚨 Reason: {reason}")
        
        # Stop recovery monitoring
        if self.recovery_initialized and self.recovery_manager:
            try:
                self.recovery_manager.stop()
                logger.info("[MainService] 🔧 Recovery manager stopped")
            except:
                pass
        
        # Update Redis with emergency info
        try:
            if self.redis_manager and not getattr(self.redis_manager, 'is_stub', False):
                self.redis_manager.safe_set("minilab:emergency:reason", reason)
                self.redis_manager.safe_set("minilab:emergency:timestamp", str(int(time.time())))
                self.redis_manager.safe_set("minilab:Status_Exp", "emergency")
        except:
            pass
        
        # Call standard emergency shutdown
        self._emergency_shutdown()
    
    def _cleanup_and_shutdown(self):
        """Cleanup finale"""
        logger.info("[MainService] 📚 === FINALIZZAZIONE v5.3 ===")
        
        # Final statistics cleanup
        if self.stats_initialized and self.statistics_manager:
            try:
                self.statistics_manager.clear_recovery_data()
                logger.info("[MainService] 📊 Statistics recovery data cleared")
            except Exception as e:
                logger.debug(f"Statistics cleanup error: {e}")
        
        # NUOVO v5.3: SystemCoordinator cleanup
        if self.coordinator_available:
            try:
                self.system_coordinator.shutdown_monitor()
                logger.info("[MainService] 🎯 SystemCoordinator monitor shutdown")
            except Exception as e:
                logger.debug(f"SystemCoordinator shutdown error: {e}")
        
        # Recovery cleanup
        if self.recovery_initialized:
            try:
                if self.recovery_manager:
                    self.recovery_manager.stop()
                    logger.info("[MainService] 🔧 Recovery manager stopped")
                    
                if self.emergency_handler:
                    self.emergency_handler.cleanup()
                    logger.info("[MainService] 🚨 Emergency handler cleanup")
                    
            except Exception as e:
                logger.error(f"[MainService] ⚠️ Recovery cleanup error: {e}")
        
        try:
            phase_mgr = self.phase_manager
            if hasattr(phase_mgr, 'set_system_phase'):
                phase_mgr.set_system_phase(SystemPhase.TERMINATED, enable_commands=False)
        except:
            pass
        
        try:
            cmd_handler = self.command_handler
            if hasattr(cmd_handler, 'stop'):
                cmd_handler.stop()
        except:
            pass
        
        try:
            led_ctrl = self.led_controller
            if hasattr(led_ctrl, 'emergency_shutdown'):
                led_ctrl.emergency_shutdown()
        except:
            pass
        
        logger.info("[MainService] 👋 Processo terminato")
    
    def get_service_status(self) -> dict:
        """Get service status with recovery info + SystemCoordinator info + Statistics info"""
        try:
            status = {
                "version": "5.3-systemcoordinator-integration",
                "is_running": self.is_running,
                "recovery_initialized": self.recovery_initialized,
                "stats_initialized": self.stats_initialized,
                "coordinator_available": self.coordinator_available,  # NUOVO v5.3
                "disable_commands": self.disable_commands,
                "timestamp": time.time()
            }
            
            # Add recovery status if available
            if self.recovery_initialized and self.recovery_manager:
                try:
                    recovery_status = self.recovery_manager.get_system_status()
                    status["recovery_status"] = recovery_status
                except:
                    status["recovery_status"] = "unavailable"
            
            # Add system health if available
            if self.recovery_initialized and self.system_recovery:
                try:
                    health_score = self.system_recovery.get_system_health_score()
                    status["health_score"] = health_score["overall_score"]
                    status["health_level"] = health_score["health_level"]
                except:
                    status["health_score"] = "unavailable"
            
            # Add LED status
            try:
                led_status = self._get_led_status()
                status["led_status"] = led_status
            except:
                status["led_status"] = "unavailable"
            
            # Add hardware readiness
            try:
                status["hardware_ready"] = self._hardware_ready_for_cycles()
            except:
                status["hardware_ready"] = False
            
            # NUOVO v5.3: Add SystemCoordinator status
            if self.coordinator_available:
                try:
                    coordinator_status = self.system_coordinator.get_monitor_status()
                    status["coordinator_status"] = {
                        "version": coordinator_status.get("version", "unknown"),
                        "services": coordinator_status.get("services", {}),
                        "monitoring": coordinator_status.get("monitoring", {}),
                        "threads": coordinator_status.get("threads", {}),
                        "performance": coordinator_status.get("performance", {})
                    }
                except:
                    status["coordinator_status"] = "unavailable"
            else:
                status["coordinator_status"] = "not_available"
            
            # Add statistics info
            if self.stats_initialized and self.statistics_manager:
                try:
                    stats_copy = self.statistics_manager.get_metrics_copy()
                    status["current_statistics"] = {
                        "cicli_completati": stats_copy.get("cicli_completati", 0),
                        "tempo_totale_cicli": stats_copy.get("tempo_totale_cicli", 0),
                        "ritardo_accumulato": stats_copy.get("ritardo_accumulato", 0),
                        "tempo_teorico_per_ciclo": stats_copy.get("tempo_teorico_per_ciclo", 60)
                    }
                except:
                    status["current_statistics"] = "unavailable"
            else:
                status["current_statistics"] = "not_initialized"
            
            return status
            
        except Exception as e:
            return {"error": str(e), "timestamp": time.time()}


# === ENTRY POINT ===
def main():
    """Entry point principale"""
    try:
        print("🚀 === AVVIO MINILAB STANDALONE v5.3 - SYSTEMCOORDINATOR INTEGRATION ===")
        main_service = MiniLabMainService()
        
        # Passa i risultati dell'inizializzazione al main service
        if hasattr(main_service, 'system_initializer') and main_service.system_initializer:
            if hasattr(main_service.system_initializer, 'last_results'):
                main_service.last_results = main_service.system_initializer.last_results
                print(f"📊 Risultati inizializzazione caricati per controllo hardware")
        
        main_service.run()
        
    except Exception as e:
        log_event(f"💥 ERRORE FATALE: {e}", "MAIN")
        import traceback
        print(f"📋 Traceback completo:\n{traceback.format_exc()}")
        sys.exit(1)
    
    finally:
        log_event("📚 === TERMINAZIONE ===", "MAIN")

if __name__ == "__main__":
    main()