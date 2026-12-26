.PHONY: run test ibo-visibility-audit
PYTHON ?= python3

run: test

test:
	PYTHONPATH=v2:. $(PYTHON) -m unittest -v v2.test_owner_command_proposal v2.test_owner_chat_move v2.test_source_setup_contracts
	PYTHONPATH=v2:. $(PYTHON) -m unittest -v v2.test_setup_final_boundaries v2.test_package7_final_recovery
	PYTHONPATH=v2:. $(PYTHON) -m unittest -v v2.test_package4_final_decision_integration
	PYTHONPATH=v2:. $(PYTHON) -m unittest -v v2.test_package8_1_prep
	PYTHONPATH=v2:. $(PYTHON) -m unittest -v v2.test_source_live_recheck
	PYTHONPATH=v2:. $(PYTHON) -m unittest -v v2.test_ibo_category_count_preview v2.test_package6_ibo_remaining v2.test_owner_chat_status
	PYTHONPATH=v2:. $(PYTHON) -m unittest -v v2.test_package_a_receipt_comparison v2.test_package2_sample_review
	PYTHONPATH=v2:. $(PYTHON) -m unittest -v v2.test_active_target_tv_audit v2.test_active_audit_identity v2.test_mpts_program_evidence v2.test_v2_setup_reconciliation
	PYTHONPATH=v2:. $(PYTHON) -m unittest -v v2.test_final_ibo_identity_audit
	PYTHONPATH=v2:. $(PYTHON) -m unittest -v v2.test_setup22_live_acceptance
	PYTHONPATH=v2:. $(PYTHON) -m unittest -v v2.test_legacy_entrypoint_regression v2.test_independent_setup_acceptance v2.test_final_independent_acceptance
	PYTHONPATH=v2:. $(PYTHON) -m unittest -v v2.test_offline_source_discovery v2.test_discovery_offline_regressions v2.test_source_loss_audit v2.test_paket4_sources v2.test_metadata_proposal_delta v2.test_owner_name_review v2.test_block2_metadata_commands v2.test_owner_transfer_membership v2.test_owner_physical_pr v2.test_section1_source_regressions v2.test_group3_acceptance v2.test_package1_url_protection v2.test_package2_connectors v2.test_package2_provider_routing v2.test_package3_common_engine v2.test_package4_owner_metadata v2.test_package5_archive_ibo v2.test_package6_setup_security v2.test_package7_manual_discovery v2.test_package8_media_quality v2.test_package9_final_acceptance v2.test_private_source_clients v2.test_production_payload_bundle v2.test_block3_publish_transaction v2.test_real_ibo_scan_offline
	PYTHONPATH=v2:. $(PYTHON) -m unittest -v v2.test_channel_command_engine
	PYTHONPATH=v2:. $(PYTHON) -m unittest -v v2.test_fast_channel_move_scope v2.test_ci_ffmpeg_bootstrap
	PYTHONPATH=v2:. $(PYTHON) -m unittest -v v2.test_ibo_import_visibility_audit
	PYTHONPATH=v2:. $(PYTHON) -m unittest -v v2.test_discovery_34_live_contract v2.test_federated_m3u_source_discovery v2.test_discovery_34 v2.test_task_ledger_integrity
	PYTHONPATH=v2:. $(PYTHON) -m unittest -v v2.test_shared_url_identity
	PYTHONPATH=v2:. $(PYTHON) -m unittest -v v2.test_shared_url_safe_probe
	PYTHONPATH=v2:. $(PYTHON) -m unittest -v v2.test_full_playlist_url_audit
	PYTHONPATH=v2:. $(PYTHON) -m unittest -v v2.test_full_playlist_av_decode
	PYTHONPATH=v2:. $(PYTHON) -m unittest -v v2.test_stream_quality_decision v2.test_package2_evidence v2.test_import_fresh_decisions v2.test_stage1_metadata_refresh v2.test_stage2_unified_runner
	PYTHONPATH=v2:. $(PYTHON) -m unittest -v v2.test_stream_health_phase_one v2.test_stream_health_monitor v2.test_stream_health_runner v2.test_stream_health_history_store v2.test_stream_health_job
	PYTHONPATH=v2:. $(PYTHON) -m unittest -v v2.test_paket4_discovery_resilience v2.test_decision_memory_migrator
	PYTHONPATH=v2:. $(PYTHON) -m unittest discover -s tests -p 'test_paket4_*.py' -v
	PYTHONPATH=v2:. $(PYTHON) -m unittest discover -s tests -p test_owner_acceptance.py -v
	PYTHONPATH=v2:. $(PYTHON) -m unittest discover -s tests -p test_approved_logo_matcher.py -v
	$(PYTHON) v2/test_playlist_invariants.py
	$(PYTHON) -m py_compile v2/discovery_34_live_contract.py v2/federated_m3u_source_discovery.py v2/discovery_provider_requests.py

# The November 23 device counts apply only to that day's repository snapshot.
# This command is strictly read-only and does not rewrite the canonical M3U8.
ibo-visibility-audit:
	PYTHONPATH=v2:. $(PYTHON) v2/ibo_import_visibility_audit.py --issue-693
