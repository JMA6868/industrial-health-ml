"""IndustrialSense AI Stage 1 research demonstration."""

import argparse

from src.harmonized_stage1_evaluation import (
    calibrate_harmonized_rms_threshold,
    evaluate_rms_recording,
)


FROZEN_RMS_THRESHOLD = 0.07467624803042527


def main():
    parser = argparse.ArgumentParser(
        description="CWRU Stage 1 Normal vs Abnormal research demo"
    )

    parser.add_argument(
        "--recording",
        type=int,
        default=108,
        help="CWRU recording ID (default: 108)",
    )

    args = parser.parse_args()

    # Recalculate the original calibration for reproducibility.
    calibrated = calibrate_harmonized_rms_threshold()

    if abs(calibrated - FROZEN_RMS_THRESHOLD) > 1e-12:
        raise RuntimeError(
            "Calibration does not match the frozen Stage 1 threshold"
        )

    result = evaluate_rms_recording(
        args.recording,
        FROZEN_RMS_THRESHOLD,
    )

    decision = "ABNORMAL" if result["detected"] else "NORMAL"

    print("=== IndustrialSense AI — Stage 1 Demo ===")
    print(f"Recording ID: {result['recording_id']}")
    print("Target sampling rate: 12000 Hz")
    print("Window size: 1200")
    print("Window step: 600")
    print(f"Frozen RMS threshold: {FROZEN_RMS_THRESHOLD:.17f}")
    print(f"Total windows: {result['total_windows']}")
    print(f"Anomalous windows: {result['anomalous_windows']}")
    print(f"Anomaly rate: {result['anomaly_rate']:.4%}")
    print("Recording alarm rule: anomaly rate > 5%")
    print(f"Stage 1 decision: {decision}")

    print()
    print("Research demonstration using previously examined CWRU data.")
    print("Not an independent validation or deployment-ready system.")


if __name__ == "__main__":
    main()
