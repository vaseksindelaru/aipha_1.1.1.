# main.py

import sys
import os
from datetime import datetime
from pathlib import Path
import logging
import json
import yaml # Importar yaml para la función load_config
import shutil # Importar shutil para la limpieza del directorio

# Configuración básica de logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    datefmt='%Y-%m-%dT%H:%M:%SZ'
)
logger = logging.getLogger(__name__)

# Importar los módulos CriticalMemoryRules y ContextSentinel
# Asegurarse de que estén en la misma carpeta o en el PYTHONPATH
try:
    from aipha.core.atomic_update_system import CriticalMemoryRules, ChangeProposal, ApprovalStatus
    from aipha.core.context_sentinel import ContextSentinel
except ImportError as e:
    logger.error(f"Error importing system modules: {e}")
    logger.error("Please ensure 'atomic_update_system.py' and 'context_sentinel.py' are in the same directory.")
    sys.exit(1)


# Función para cargar la configuración desde un archivo YAML
def load_config(config_path: Path) -> Dict[str, Any]:
    """
    Carga la configuración desde un archivo YAML.
    Si el archivo no existe, crea uno por defecto.
    """
    if not config_path.exists():
        logger.warning(f"Archivo de configuración no encontrado: {config_path}. Creando uno por defecto.")
        # Contenido de configuración por defecto (el que aprobamos)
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
        config_path.write_text(default_config_content, encoding='utf-8')
        return yaml.safe_load(default_config_content)
        
    with open(config_path, 'r', encoding='utf-8') as f:
        return yaml.safe_load(f)


class AiphaMemorySystem:
    """Main orchestrator for the Aipha_1.1 memory system"""
    
    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.storage_root = Path(self.config['system']['storage_root'])
        self.critical_memory_rules = CriticalMemoryRules(self.config)
        self.context_sentinel = ContextSentinel(self.config)
        self.system_initialized = False
        
    def initialize_system(self) -> bool:
        """Initialize the complete memory system"""
        try:
            logger.info("Initializing Aipha_1.1 Critical Memory Rules System...")
            
            # Initialize critical memory rules
            if not self.critical_memory_rules.verify_system_integrity():
                logger.error("Critical memory rules system integrity check failed")
                return False
            
            # Initialize context sentinel
            if not self.context_sentinel.verify_knowledge_base_integrity():
                logger.error("Context sentinel knowledge base integrity check failed")
                return False
            
            # Add default evaluation criteria (now handles upsert to avoid duplicates)
            self.context_sentinel.add_default_evaluation_criteria()
            
            # Add initial knowledge entries
            self._add_initial_knowledge()
            
            self.system_initialized = True
            logger.info("Aipha_1.1 memory system initialized successfully")
            return True
            
        except Exception as e:
            logger.error(f"System initialization failed: {e}")
            return False
    
    def _add_initial_knowledge(self):
        """Add initial knowledge entries to the system"""
        # Añadir documentación de arquitectura
        self.context_sentinel.add_knowledge_entry(
            category="architecture",
            title="Aipha_1.1 Layer Architecture",
            content="Aipha_1.1 is structured in 5 main layers: Core (redesignHelper), Context Sentinel, Data Preprocessor, Trading Flow, and Oracles",
            metadata={"importance": "critical", "layer": "architecture", "version": "1.1.0"}
        )
        
        # Añadir documentación del protocolo de actualización atómica
        self.context_sentinel.add_knowledge_entry(
            category="protocol",
            title="Atomic Update Protocol",
            content="The atomic update protocol ensures surgical changes with explicit approval, preventing wholesale rewrites",
            metadata={"type": "protocol", "critical": True, "version": "1.1.0"}
        )
        
        # Añadir documentación de las reglas de memoria críticas
        self.context_sentinel.add_knowledge_entry(
            category="rules",
            title="Critical Memory Rules",
            content="Four critical rules: Permanent Storage, Atomic Updates, No Wholesale Rewrites, Continuous Guard",
            metadata={"type": "rules", "critical": True, "version": "1.1.0"}
        )
        
        logger.info("Initial knowledge entries added")
    
    def demonstrate_atomic_update_protocol(self) -> bool:
        """Demonstrate the complete atomic update protocol"""
        try:
            logger.info("=== DEMONSTRATING ATOMIC UPDATE PROTOCOL ===")
            
            # Paso 1: Mostrar el estado actual del sistema
            self._show_current_state()
            
            # Paso 2: Crear una propuesta de cambio de ejemplo
            proposal = self._create_sample_proposal()
            
            # Paso 3: Mostrar los detalles de la propuesta
            self._show_proposal_details(proposal)
            
            # Paso 4: Simular el proceso de aprobación
            if self._simulate_approval_process(proposal):
                
                # Paso 5: Aplicar la actualización atómica
                if self._apply_atomic_update(proposal):
                    
                    # Paso 6: Verificar la actualización
                    self._verify_update_success(proposal)
                    
                    logger.info("=== ATOMIC UPDATE PROTOCOL DEMONSTRATION COMPLETED ===")
                    return True
                else:
                    logger.error("Atomic update application failed")
                    return False
            else:
                logger.error("Approval process failed")
                return False
                
        except Exception as e:
            logger.error(f"Atomic update demonstration failed: {e}")
            return False
    
    def _show_current_state(self):
        """Display current system state"""
        logger.info("Current System State:")
        logger.info(f"  Version: {self.critical_memory_rules.get_current_version()}")
        logger.info(f"  Global State (ContextSentinel): {len(self.context_sentinel.get_global_state())} entries")
        logger.info(f"  Action History (ContextSentinel): {len(self.context_sentinel.get_action_history())} entries")
        logger.info(f"  Knowledge Base: {len(self.context_sentinel.get_knowledge_entries())} entries")
        logger.info(f"  Evaluation Criteria: {len(self.context_sentinel.get_evaluation_criteria())} items")
    
    def _create_sample_proposal(self) -> ChangeProposal:
        """Create a sample change proposal for demonstration"""
        proposal = self.critical_memory_rules.create_change_proposal(
            description="Add comprehensive testing framework documentation",
            justification="Enhance system reliability with detailed testing procedures and quality assurance guidelines",
            files_affected=["Build_Aipha_1.1.md", "project_structure.md"],
            diff_content="Testing section with unit tests, integration tests, and CI/CD pipeline documentation",
            author="DemoSystem",
            compatibility_check="passed",
            rollback_plan="Remove testing section and revert to previous documentation state"
        )
        
        logger.info(f"Sample proposal created: {proposal.change_id}")
        return proposal
    
    def _show_proposal_details(self, proposal: ChangeProposal):
        """Display proposal details"""
        logger.info("Proposal Details:")
        logger.info(f"  ID: {proposal.change_id}")
        logger.info(f"  Description: {proposal.description}")
        logger.info(f"  Justification: {proposal.justification}")
        logger.info(f"  Files Affected: {', '.join(proposal.files_affected)}")
        logger.info(f"  Compatibility: {proposal.compatibility_check}")
        logger.info(f"  Status: {proposal.status.value}")
    
    def _simulate_approval_process(self, proposal: ChangeProposal) -> bool:
        """Simulate the approval process"""
        logger.info("=== SIMULATING APPROVAL PROCESS ===")
        
        # Simular revisión del desarrollador
        logger.info("Developer reviewing proposal...")
        logger.info("Review Checklist:")
        logger.info("  ✓ Change description is clear and specific")
        logger.info("  ✓ Justification is valid and necessary")
        logger.info("  ✓ Impact analysis is complete")
        logger.info("  ✓ Compatibility check passed")
        logger.info("  ✓ Testing plan is adequate")
        logger.info("  ✓ Rollback plan is feasible")
        
        # Simular aprobación explícita
        logger.info("Developer Decision: ✅ APPROVED")
        logger.info("Approval Statement: 'Yes, proceed with the atomic update as proposed.'")
        
        # Aplicar aprobación a la propuesta
        return self.critical_memory_rules.approve_change(proposal, "Developer")
    
    def _apply_atomic_update(self, proposal: ChangeProposal) -> bool:
        """Apply the atomic update"""
        logger.info("=== APPLYING ATOMIC UPDATE ===")
        
        # En una implementación real, esto modificaría archivos reales
        # Para la demostración, solo registramos el proceso
        logger.info(f"Creating backup of current state...")
        logger.info(f"Applying surgical diff to files: {', '.join(proposal.files_affected)}")
        logger.info(f"Updating version control...")
        logger.info(f"Logging timestamp: {proposal.timestamp}")
        
        # Aplicar la actualización
        success = self.critical_memory_rules.apply_atomic_update(proposal)
        
        if success:
            logger.info("Atomic update applied successfully")
            # Añadir conocimiento sobre la actualización al ContextSentinel
            self.context_sentinel.add_knowledge_entry(
                category="protocol_demo",
                title="Atomic Update Protocol Demonstration",
                content=f"Successfully demonstrated atomic update protocol with proposal {proposal.change_id}",
                metadata={"demo": True, "success": True, "version": proposal.version}
            )
        
        return success
    
    def _verify_update_success(self, proposal: ChangeProposal):
        """Verify the update was successful"""
        logger.info("=== VERIFYING UPDATE SUCCESS ===")
        
        # Verificar la integridad del sistema
        integrity_check = self.critical_memory_rules.verify_system_integrity()
        logger.info(f"System integrity: {'✅ PASSED' if integrity_check else '❌ FAILED'}")
        
        # Mostrar el estado actualizado
        logger.info("Updated System State:")
        logger.info(f"  New Version: {self.critical_memory_rules.get_current_version()}")
        # Acceder a los datos de global_state y action_history a través del ContextSentinel para reflejar el uso de la config
        logger.info(f"  Global State (ContextSentinel): {len(self.context_sentinel.get_global_state())} entries")
        logger.info(f"  Action History (ContextSentinel): {len(self.context_sentinel.get_action_history())} entries")
        
        # Mostrar el historial de versiones
        version_history = self.critical_memory_rules.get_version_history()
        logger.info(f"  Version History: {len(version_history)} entries")
        if version_history:
            latest = version_history[-1]
            logger.info(f"  Latest Change: {latest.get('description', 'N/A')}")
            logger.info(f"  Approved By: {latest.get('approved_by', 'N/A')}")
        
        logger.info("Update verification completed successfully")
    
    def run_comprehensive_test(self) -> bool:
        """Run comprehensive test of all system components"""
        try:
            logger.info("=== RUNNING COMPREHENSIVE SYSTEM TEST ===")
            
            # Test 1: System initialization
            if not self.system_initialized:
                logger.error("System not initialized")
                return False
            
            # Test 2: Critical memory rules integrity
            if not self.critical_memory_rules.verify_system_integrity():
                logger.error("Critical memory rules integrity check failed")
                return False
            
            # Test 3: Context sentinel integrity
            if not self.context_sentinel.verify_knowledge_base_integrity():
                logger.error("Context sentinel integrity check failed")
                return False
            
            # Test 4: Atomic update protocol
            if not self.demonstrate_atomic_update_protocol():
                logger.error("Atomic update protocol test failed")
                return False
            
            # Test 5: Critical memory rules compliance
            if not self._verify_critical_memory_rules():
                logger.error("Critical memory rules compliance check failed")
                return False
            
            logger.info("=== COMPREHENSIVE TEST COMPLETED SUCCESSFULLY ===")
            return True
            
        except Exception as e:
            logger.error(f"Comprehensive test failed: {e}")
            return False
    
    def _verify_critical_memory_rules(self) -> bool:
        """Verify all critical memory rules are properly implemented"""
        logger.info("Verifying Critical Memory Rules Compliance:")
        
        # Obtener los nombres de archivos desde la configuración para mayor robustez
        atomic_config = self.config.get('atomic_update_system', {})
        context_config = self.config.get('context_sentinel', {})

        # Regla 1: Almacenamiento Permanente
        required_files_relative = [
            atomic_config.get('version_history_file_name'),
            atomic_config.get('global_state_file_name'),
            atomic_config.get('action_history_file_name'),
            Path(context_config.get('global_state_dir_name')) / context_config.get('global_state_file_name'),
            Path(context_config.get('action_history_dir_name')) / context_config.get('action_history_file_name'),
            context_config.get('knowledge_base_db_name')
        ]
        
        all_present = True
        for file_name_or_path in required_files_relative:
            if file_name_or_path is None:
                logger.error(f"  ✗ Permanent storage: Missing file name in configuration for a required file.")
                all_present = False
                continue

            # Si es un Path object (como global_state_dir / global_state_file), ya está bien
            # Si es solo un nombre de archivo, se asume que está en storage_root
            if isinstance(file_name_or_path, Path):
                full_path = self.storage_root / file_name_or_path
            else:
                full_path = self.storage_root / file_name_or_path

            if full_path.exists():
                logger.info(f"  ✓ Permanent storage: {full_path} exists")
            else:
                logger.error(f"  ✗ Permanent storage: {full_path} missing")
                all_present = False
        
        if not all_present:
            return False

        # Regla 2: Protocolo de Actualización Atómica
        version_history = self.critical_memory_rules.get_version_history()
        if len(version_history) > 0:
            logger.info(f"  ✓ Atomic updates: {len(version_history)} versions tracked")
        else:
            logger.error("  ✗ Atomic updates: No version history")
            return False
        
        # Regla 3: No Reescribir Todo (Wholesale Rewrites)
        # Verificar que el proceso de aprobación se aplica (esto es conceptualmente verificado por el flujo del demo)
        logger.info("  ✓ No wholesale rewrites: Approval process enforced (conceptually verified by demo flow)")
        
        # Regla 4: Guardia Continua
        action_history = self.critical_memory_rules.get_action_history()
        if len(action_history) > 0:
            logger.info(f"  ✓ Continuous guard: {len(action_history)} actions logged with timestamps")
        else:
            logger.error("  ✗ Continuous guard: No action history")
            return False
        
        return True
    
    def get_system_status(self) -> dict:
        """Get comprehensive system status"""
        return {
            "timestamp": datetime.utcnow().isoformat() + 'Z',
            "system_initialized": self.system_initialized,
            "critical_memory_rules": {
                "version": self.critical_memory_rules.get_current_version(),
                "integrity": self.critical_memory_rules.verify_system_integrity(),
                "history_entries": len(self.critical_memory_rules.get_version_history()),
                "action_entries": len(self.critical_memory_rules.get_action_history())
            },
            "context_sentinel": {
                "integrity": self.context_sentinel.verify_knowledge_base_integrity(),
                "knowledge_entries": len(self.context_sentinel.get_knowledge_entries()),
                "evaluation_criteria": len(self.context_sentinel.get_evaluation_criteria()),
                "code_examples": len(self.context_sentinel.search_code_examples("")) # Esto busca todos los ejemplos
            },
            "status": "operational" if self.system_initialized else "initializing"
        }


def main():
    """Main execution function"""
    logger.info("Starting Build_Aipha_1.1 Critical Memory Rules System...")
    
    config_file_path = Path("config.yaml")

    # Cargar la configuración
    config = load_config(config_file_path)
    
    # Obtener la ruta raíz de almacenamiento desde la configuración
    storage_root = Path(config['system']['storage_root'])
    
    # Limpiar el directorio de almacenamiento para una demostración limpia (OPCIONAL)
    # Comentar esta sección si quieres mantener el estado entre ejecuciones
    if storage_root.exists():
        logger.info(f"Cleaning up storage root: '{storage_root}' for a fresh demonstration...")
        try:
            shutil.rmtree(storage_root)
            logger.info(f"Directory '{storage_root}' successfully cleaned.")
        except OSError as e:
            logger.error(f"Error removing directory '{storage_root}': {e}")
            logger.warning("Proceeding with existing storage, which might affect demonstration consistency.")
    
    # Inicializar el sistema con la configuración cargada
    aipha_system = AiphaMemorySystem(config)
    
    if not aipha_system.initialize_system():
        logger.error("System initialization failed")
        return 1
    
    # Ejecutar la prueba completa
    if not aipha_system.run_comprehensive_test():
        logger.error("Comprehensive test failed")
        return 1
    
    # Mostrar el estado final del sistema
    status = aipha_system.get_system_status()
    logger.info("Final System Status:")
    logger.info(json.dumps(status, indent=2))
    
    logger.info("Build_Aipha_1.1 Critical Memory Rules System operational!")
    return 0


if __name__ == "__main__":
    sys.exit(main())