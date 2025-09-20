# aipha/core/atomic_update_system.py

import json
import hashlib
import os
from datetime import datetime
from pathlib import Path
from typing import Dict, Any, Optional, List
import logging
import yaml
from dataclasses import dataclass, asdict
from enum import Enum

# Configuración básica de logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    datefmt='%Y-%m-%dT%H:%M:%SZ'
)
logger = logging.getLogger(__name__)

# Función para cargar la configuración desde un archivo YAML
def load_config(config_path: Path) -> Dict[str, Any]:
    """
    Carga la configuración desde un archivo YAML.
    """
    if not config_path.exists():
        logger.error(f"Archivo de configuración no encontrado: {config_path}. Creando uno por defecto.")
        # Crear un config.yaml por defecto si no existe
        default_config_content = """
system:
  storage_root: "./aipha_memory_storage"

atomic_update_system:
  version_history_file_name: "VERSION_HISTORY.json"
  global_state_file_name: "global_state.json"
  action_history_file_name: "action_history.json"
  dependencies_lock_file_name: "dependencies.lock.json"
  backups_dir_name: "backups"
  config_dir_name: "config"

context_sentinel:
  knowledge_base_db_name: "knowledge_base.db"
  global_state_dir_name: "global_state"
  global_state_file_name: "current_state.json"
  action_history_dir_name: "action_history"
  action_history_file_name: "current_history.json"
"""
        config_path.write_text(default_config_content)
        return yaml.safe_load(default_config_content)
        
    with open(config_path, 'r', encoding='utf-8') as f:
        return yaml.safe_load(f)


class ChangeType(Enum):
    """Types of changes that can be applied"""
    MAJOR = "major"
    MINOR = "minor" 
    PATCH = "patch"
    EMERGENCY = "emergency"


class ApprovalStatus(Enum):
    """Status of change approval"""
    PENDING = "pending"
    APPROVED = "approved"
    REJECTED = "rejected"
    ROLLED_BACK = "rolled_back"


@dataclass
class ChangeProposal:
    """Represents a proposed change to the system"""
    change_id: str
    timestamp: str
    version: str
    author: str
    description: str
    justification: str
    files_affected: List[str]
    diff_content: str
    compatibility_check: str
    rollback_plan: str
    status: ApprovalStatus = ApprovalStatus.PENDING
    approved_by: Optional[str] = None
    approval_timestamp: Optional[str] = None


@dataclass
class VersionInfo:
    """Version information for the system"""
    major: int
    minor: int
    patch: int
    build_timestamp: str
    
    def __str__(self):
        return f"{self.major}.{self.minor}.{self.patch}-{self.build_timestamp}"


class CriticalMemoryRules:
    """Implements the critical memory rules for permanent storage and atomic updates"""
    
    def __init__(self, config: Dict[str, Any]):
        # Cargar configuraciones específicas para CriticalMemoryRules
        atomic_config = config.get('atomic_update_system', {})
        system_config = config.get('system', {})

        self.storage_root = Path(system_config.get('storage_root', "."))
        self.storage_root.mkdir(parents=True, exist_ok=True) # Asegurarse de que el directorio raíz exista
        
        # Rutas de archivos y directorios basadas en la configuración
        self.version_history_file = self.storage_root / atomic_config.get('version_history_file_name', "VERSION_HISTORY.json")
        self.global_state_file = self.storage_root / atomic_config.get('global_state_file_name', "global_state.json")
        self.action_history_file = self.storage_root / atomic_config.get('action_history_file_name', "action_history.json")
        
        self.config_dir = self.storage_root / atomic_config.get('config_dir_name', "config")
        self.config_dir.mkdir(exist_ok=True)
        self.dependencies_file = self.config_dir / atomic_config.get('dependencies_lock_file_name', "dependencies.lock.json")
        
        self.backups_dir = self.storage_root / atomic_config.get('backups_dir_name', "backups")
        self.backups_dir.mkdir(exist_ok=True)
        
        self.current_version = self._load_current_version()
        self._initialize_storage()
    
    def _initialize_storage(self):
        """Initialize storage files if they don't exist"""
        for f_path in [self.version_history_file, self.global_state_file, self.action_history_file, self.dependencies_file]:
            if not f_path.exists():
                # Para version_history y action_history son listas, para global_state y dependencies_file son diccionarios
                default_content = [] if f_path == self.version_history_file or f_path == self.action_history_file else {}
                with open(f_path, 'w', encoding='utf-8') as f:
                    json.dump(default_content, f, indent=2)
                logger.info(f"Initialized storage file: {f_path.name}")
    
    def _create_version_history(self):
        """Create initial version history"""
        initial_version = {
            "version": str(self.current_version),
            "timestamp": datetime.utcnow().isoformat() + 'Z',
            "status": "active",
            "author": "System",
            "approved_by": "Developer",
            "changes": ["Initial system initialization"],
            "files_affected": ["all"],
            "compatibility_check": "passed",
            "rollback_available": False
        }
        
        with open(self.version_history_file, 'w', encoding='utf-8') as f:
            json.dump([initial_version], f, indent=2)
    
    def _create_global_state(self):
        """Create initial global state"""
        global_state = {
            "version": str(self.current_version),
            "timestamp": datetime.utcnow().isoformat() + 'Z',
            "system_status": "active",
            "components": {
                "redesign_helper": "operational",
                "context_sentinel": "operational",
                "change_proposer": "ready",
                "proposal_evaluator": "ready",
                "codecraft_sage": "ready",
                "meta_improver": "ready"
            },
            "latest_proposal": None,
            "proposal_evaluation": None,
            "implementation_details": None,
            "integration_status": None
        }
        
        with open(self.global_state_file, 'w', encoding='utf-8') as f:
            json.dump(global_state, f, indent=2)
    
    def _create_action_history(self):
        """Create initial action history"""
        initial_action = {
            "timestamp": datetime.utcnow().isoformat() + 'Z',
            "action": "System: CriticalMemoryRules initialized",
            "agent": "System",
            "component": "critical_memory_rules",
            "status": "success",
            "details": {
                "message": "Critical memory rules system initialized",
                "version": str(self.current_version)
            }
        }
        
        with open(self.action_history_file, 'w', encoding='utf-8') as f:
            json.dump([initial_action], f, indent=2)
    
    def _load_current_version(self) -> VersionInfo:
        """Load the current version from version history"""
        if self.version_history_file.exists() and self.version_history_file.stat().st_size > 0:
            try:
                with open(self.version_history_file, 'r', encoding='utf-8') as f:
                    history = json.load(f)
                    if history:
                        latest = history[-1]
                        version_str_parts = latest["version"].split('-')
                        version_num_parts = version_str_parts[0].split('.')
                        major, minor, patch = map(int, version_num_parts)
                        build_timestamp = latest["timestamp"]
                        return VersionInfo(major, minor, patch, build_timestamp)
            except json.JSONDecodeError as e:
                logger.error(f"Error decoding JSON from {self.version_history_file}: {e}")
            except Exception as e:
                logger.error(f"Error loading current version: {e}")
        
        # Default initial version if file doesn't exist or is empty/corrupt
        return VersionInfo(1, 1, 0, datetime.utcnow().isoformat() + 'Z')
    
    def create_change_proposal(self, 
                             description: str,
                             justification: str,
                             files_affected: List[str],
                             diff_content: str,
                             author: str,
                             compatibility_check: str = "passed",
                             rollback_plan: str = "Revert to previous version") -> ChangeProposal:
        """Create a new change proposal"""
        
        # Generate unique change ID
        change_id = hashlib.md5(f"{description}{datetime.utcnow().isoformat()}".encode()).hexdigest()[:8]
        
        # Increment version
        # La versión se incrementa solo en el parche por defecto para propuestas.
        # Una versión mayor o menor dependería del tipo de cambio y aprobación específica.
        new_version = VersionInfo(
            self.current_version.major,
            self.current_version.minor,
            self.current_version.patch + 1,
            datetime.utcnow().isoformat() + 'Z'
        )
        
        proposal = ChangeProposal(
            change_id=change_id,
            timestamp=datetime.utcnow().isoformat() + 'Z',
            version=str(new_version),
            author=author,
            description=description,
            justification=justification,
            files_affected=files_affected,
            diff_content=diff_content,
            compatibility_check=compatibility_check,
            rollback_plan=rollback_plan
        )
        
        logger.info(f"Change proposal created: {change_id} - {description}")
        self._record_action(f"ChangeProposal: Proposal '{change_id}' created", agent="CriticalMemoryRules", component="atomic_update_system")
        
        return proposal
    
    def approve_change(self, proposal: ChangeProposal, approved_by: str) -> bool:
        """Approve a change proposal"""
        if proposal.status != ApprovalStatus.PENDING:
            logger.error(f"Proposal {proposal.change_id} is not pending approval")
            return False
        
        proposal.status = ApprovalStatus.APPROVED
        proposal.approved_by = approved_by
        proposal.approval_timestamp = datetime.utcnow().isoformat() + 'Z'
        
        logger.info(f"Change proposal approved: {proposal.change_id} by {approved_by}")
        self._record_action(f"Approval: Proposal '{proposal.change_id}' approved by {approved_by}", agent="CriticalMemoryRules", component="atomic_update_system")
        
        return True
    
    def reject_change(self, proposal: ChangeProposal, rejected_by: str, reason: str) -> bool:
        """Reject a change proposal"""
        if proposal.status != ApprovalStatus.PENDING:
            logger.error(f"Proposal {proposal.change_id} is not pending approval")
            return False
        
        proposal.status = ApprovalStatus.REJECTED
        proposal.approved_by = rejected_by
        proposal.approval_timestamp = datetime.utcnow().isoformat() + 'Z'
        
        logger.info(f"Change proposal rejected: {proposal.change_id} by {rejected_by} - {reason}")
        self._record_action(f"Rejection: Proposal '{proposal.change_id}' rejected by {rejected_by} - {reason}", agent="CriticalMemoryRules", component="atomic_update_system")
        
        return True
    
    def apply_atomic_update(self, proposal: ChangeProposal) -> bool:
        """Apply an approved change using atomic update protocol"""
        if proposal.status != ApprovalStatus.APPROVED:
            logger.error(f"Cannot apply unapproved proposal: {proposal.change_id}")
            return False
        
        try:
            # 1. Create backup
            self._create_backup()
            
            # 2. Apply the change (in a real implementation, this would modify files)
            logger.info(f"Applying atomic update: {proposal.change_id}")
            logger.info(f"Files affected: {', '.join(proposal.files_affected)}")
            logger.info(f"Change description: {proposal.description}")
            
            # TODO: Implement actual file patching here using proposal.diff_content
            # For now, we simulate by updating the global state.
            global_state = self._load_json(self.global_state_file)
            global_state[f"last_applied_proposal_{proposal.change_id}"] = asdict(proposal)
            self._save_json(self.global_state_file, global_state)
            logger.info(f"Simulated application of changes for proposal {proposal.change_id} in global_state.")

            # 3. Update version history
            self._update_version_history(proposal)
            
            # 4. Update current version
            version_num_parts = proposal.version.split('-')[0].split('.')
            self.current_version = VersionInfo(
                int(version_num_parts[0]),
                int(version_num_parts[1]),
                int(version_num_parts[2]),
                datetime.utcnow().isoformat() + 'Z'
            )
            
            # 5. Verify integrity (simplified for now, actual implementation would run tests)
            if not self.verify_system_integrity():
                raise RuntimeError("System integrity check failed after applying update.")

            # Record successful application
            self._record_action(f"AtomicUpdate: Proposal '{proposal.change_id}' applied successfully", agent="CriticalMemoryRules", component="atomic_update_system")
            
            logger.info(f"Atomic update completed: {proposal.change_id}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to apply atomic update: {e}")
            self._record_action(f"Error: Failed to apply proposal '{proposal.change_id}' - {e}", agent="CriticalMemoryRules", component="atomic_update_system", status="failure")
            # En un sistema real, aquí se implementaría una lógica de rollback
            return False
    
    def _create_backup(self):
        """Create a backup of current state"""
        backup_timestamp = datetime.utcnow().isoformat().replace(':', '-') + 'Z'
        backup_dir = self.backups_dir / backup_timestamp
        backup_dir.mkdir(parents=True, exist_ok=True)
        
        # Backup key files
        files_to_backup = [
            self.version_history_file,
            self.global_state_file,
            self.action_history_file,
            self.dependencies_file # Incluir el archivo de dependencias
        ]
        
        for file_path in files_to_backup:
            if file_path.exists():
                backup_path = backup_dir / file_path.name
                # Usar shutil.copy2 para copiar metadata, si se quiere copiar el contenido
                # Para eficiencia, os.link crea un hard link (no copia el contenido)
                try:
                    os.link(file_path, backup_path)
                except OSError: # Si el hard link falla (ej. diferentes sistemas de archivos), copiamos
                    with open(file_path, 'r', encoding='utf-8') as src, open(backup_path, 'w', encoding='utf-8') as dst:
                        dst.write(src.read())
            else:
                logger.warning(f"File not found for backup: {file_path}")
        
        logger.info(f"Backup created: {backup_dir}")
        self._record_action(f"Backup: System state backed up to {backup_dir}", agent="CriticalMemoryRules", component="atomic_update_system")
    
    def _update_version_history(self, proposal: ChangeProposal):
        """Update version history with new change"""
        version_entry = {
            "version": proposal.version,
            "timestamp": proposal.timestamp,
            "status": "active",
            "author": proposal.author,
            "approved_by": proposal.approved_by,
            "changes": [proposal.description],
            "files_affected": proposal.files_affected,
            "compatibility_check": proposal.compatibility_check,
            "rollback_available": True,
            "change_id": proposal.change_id
        }
        
        # Load existing history
        history = self._load_json(self.version_history_file)
        
        # Add new entry
        history.append(version_entry)
        
        # Save updated history
        self._save_json(self.version_history_file, history)
        
        logger.info(f"Version history updated: {proposal.version}")
    
    def _record_action(self, action_description: str, agent: str = "CriticalMemoryRules", component: str = "atomic_update_system", status: str = "success", details: Optional[Dict[str, Any]] = None):
        """Record an action in the action history"""
        action = {
            "timestamp": datetime.utcnow().isoformat() + 'Z',
            "action": action_description,
            "agent": agent,
            "component": component,
            "status": status
        }
        if details:
            action['details'] = details
        
        # Load existing history
        history = self._load_json(self.action_history_file)
        
        # Add new action
        history.append(action)
        
        # Save updated history
        self._save_json(self.action_history_file, history)
    
    def _load_json(self, file_path: Path) -> Any:
        """Helper to load JSON data from a file, handling empty/non-existent files."""
        if not file_path.exists() or file_path.stat().st_size == 0:
            return [] if "history" in file_path.name else {}
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        except json.JSONDecodeError as e:
            logger.error(f"Error decoding JSON from {file_path}: {e}")
            # Retorna un valor por defecto seguro en caso de error de lectura
            return [] if "history" in file_path.name else {}
            
    def _save_json(self, file_path: Path, data: Any):
        """Helper to save JSON data to a file."""
        with open(file_path, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2)

    def get_version_history(self) -> List[Dict[str, Any]]:
        """Get complete version history"""
        return self._load_json(self.version_history_file)
    
    def get_action_history(self) -> List[Dict[str, Any]]:
        """Get complete action history"""
        return self._load_json(self.action_history_file)
    
    def get_current_version(self) -> str:
        """Get current version string"""
        return str(self.current_version)
    
    def verify_system_integrity(self) -> bool:
        """Verify system integrity and compliance"""
        try:
            # Check all required files exist
            required_files = [
                self.version_history_file,
                self.global_state_file,
                self.action_history_file,
                self.dependencies_file
            ]
            
            for file_path in required_files:
                if not file_path.exists():
                    logger.error(f"Missing required file: {file_path}")
                    return False
                # También verificar que no estén vacíos si se espera contenido
                if file_path.stat().st_size == 0 and ("history" in file_path.name or "state" in file_path.name or "dependencies" in file_path.name):
                    logger.warning(f"Required file is empty: {file_path}")
                    # Depende de si un archivo vacío se considera un error o un estado inicial válido
                    # Por ahora, un warning es suficiente, pero si el sistema depende de un contenido mínimo, esto debería ser un error.
            
            # Validate version history format and latest version status
            version_history = self.get_version_history()
            if not version_history:
                logger.error("Version history is empty or could not be loaded")
                return False
            
            latest_version = version_history[-1]
            if latest_version.get("status") != "active":
                logger.error("Latest version in history is not active")
                return False
            
            logger.info("System integrity verified successfully.")
            return True
            
        except Exception as e:
            logger.error(f"System integrity check failed: {e}")
            return False


# Example usage and testing
if __name__ == "__main__":
    # --- Preparar el archivo de configuración para la demostración ---
    config_file_path = Path("config.yaml")
    # Borrar el archivo de configuración y la carpeta de almacenamiento para una demostración limpia
    if config_file_path.exists():
        config_file_path.unlink()
    
    # Cargar la configuración (creará uno por defecto si no existe)
    config = load_config(config_file_path)
    
    # Limpiar el directorio de almacenamiento si existe para una demostración limpia
    storage_root = Path(config['system']['storage_root'])
    if storage_root.exists():
        import shutil
        shutil.rmtree(storage_root)
        logger.info(f"Directorio de almacenamiento '{storage_root}' limpiado.")

    # --- Inicializar el sistema con la configuración ---
    system = CriticalMemoryRules(config)
    
    logger.info(f"Current version: {system.get_current_version()}")
    logger.info(f"System integrity: {system.verify_system_integrity()}")
    
    # Crear una propuesta de cambio de prueba
    proposal = system.create_change_proposal(
        description="Add testing documentation to Build_Aipha_1.1 guide",
        justification="Enhance guide with comprehensive testing procedures",
        files_affected=["Build_Aipha_1.1.md"],
        diff_content="Testing section addition with code examples",
        author="TestSystem"
    )
    
    logger.info(f"Created proposal: {proposal.change_id}")
    
    # Simular aprobación
    system.approve_change(proposal, "Developer")
    logger.info(f"Proposal approved by: {proposal.approved_by}")
    
    # Aplicar la actualización atómica
    success = system.apply_atomic_update(proposal)
    logger.info(f"Atomic update successful: {success}")
    
    # Mostrar el historial de versiones
    version_history = system.get_version_history()
    logger.info(f"Version history entries: {len(version_history)}")
    
    # Mostrar el historial de acciones
    action_history = system.get_action_history()
    logger.info(f"Action history entries: {len(action_history)}")
    
    logger.info(f"Final version: {system.get_current_version()}")
    logger.info(f"Final integrity: {system.verify_system_integrity()}")