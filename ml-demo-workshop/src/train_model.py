#!/usr/bin/env python3
"""
Diabetes Prediction Model Training - Offline & IPFS Integration

This script can work with local JSON files or fetch datasets from IPFS using CID.
Results are saved to organized output directories for easy analysis.

Author: ETH Nigeria Workshop
"""

import json
import sys
import os
import urllib.request
import urllib.error
from datetime import datetime
import random
from pathlib import Path

# Configuration
IPFS_GATEWAY_URLS = [
    "https://ipfs.io/ipfs/",
    "https://gateway.pinata.cloud/ipfs/",
    "https://cloudflare-ipfs.com/ipfs/",
    "https://dweb.link/ipfs/",
    "https://4everland.io/ipfs/"
]

SAMPLE_SIZE = 100  # Used for sample data generation when no input provided
OUTPUT_BASE_DIR = "training_outputs"  # Base directory for all outputs


def create_output_directory():
    """Create a timestamped output directory for this training run"""
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    output_dir = Path(OUTPUT_BASE_DIR) / f"training_run_{timestamp}"
    output_dir.mkdir(parents=True, exist_ok=True)
    return output_dir


def load_local_dataset(file_path):
    """Load dataset from a local JSON file"""
    try:
        print(f"📁 Loading dataset from local file: {file_path}")
        
        if not os.path.exists(file_path):
            print(f"❌ File not found: {file_path}")
            return None
        
        with open(file_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        # Validate dataset structure
        if validate_dataset_structure(data):
            print(f"✅ Local dataset loaded and validated successfully")
            return data
        else:
            print(f"❌ Invalid dataset structure in local file")
            return None
            
    except json.JSONDecodeError as e:
        print(f"❌ Invalid JSON in file: {e}")
        return None
    except Exception as e:
        print(f"❌ Error loading local file: {e}")
        return None


def fetch_dataset_from_ipfs(cid, max_retries=3):
    """Fetch diabetes dataset from IPFS using CID with fallback gateways"""
    if not cid or cid == "QmYourDatasetCIDHere":
        print("❌ No valid CID provided. Please upload a dataset and provide the CID.")
        print("   Example: python train_model.py QmActualDatasetCID")
        return None
    
    print(f"🔄 Fetching dataset from IPFS...")
    print(f"📋 CID: {cid}")
    
    for attempt in range(max_retries):
        for i, gateway_url in enumerate(IPFS_GATEWAY_URLS):
            try:
                url = f"{gateway_url}{cid}"
                print(f"   Trying gateway {i+1}/{len(IPFS_GATEWAY_URLS)}: {gateway_url}")
                
                # Add headers to appear as a regular browser request
                request = urllib.request.Request(
                    url,
                    headers={
                        'User-Agent': 'Mozilla/5.0 (compatible; Dataset-Fetcher/1.0)',
                        'Accept': 'application/json, text/plain, */*'
                    }
                )
                
                with urllib.request.urlopen(request, timeout=30) as response:
                    print(f"✅ Successfully connected to {gateway_url}")
                    data = json.loads(response.read().decode())
                    
                    # Validate dataset structure
                    if validate_dataset_structure(data):
                        print(f"✅ Dataset validation successful")
                        return data
                    else:
                        print(f"❌ Invalid dataset structure from {gateway_url}")
                        continue
                        
            except urllib.error.HTTPError as e:
                print(f"   ❌ HTTP Error {e.code}: {e.reason}")
                continue
            except urllib.error.URLError as e:
                print(f"   ❌ Connection failed: {e.reason}")
                continue
            except json.JSONDecodeError:
                print(f"   ❌ Invalid JSON response from {gateway_url}")
                continue
            except Exception as e:
                print(f"   ❌ Unexpected error: {e}")
                continue
        
        if attempt < max_retries - 1:
            print(f"   🔄 Retrying... (attempt {attempt + 2}/{max_retries})")
    
    print("❌ Failed to fetch dataset from all IPFS gateways")
    return None


def validate_dataset_structure(data):
    """Validate that the fetched data has the expected structure"""
    try:
        # Check if it's a complete dataset with metadata
        if isinstance(data, dict) and 'data' in data and 'metadata' in data:
            dataset = data['data']
        elif isinstance(data, list):
            # Direct array of patient records
            dataset = data
        else:
            return False
        
        if not dataset or len(dataset) == 0:
            return False
        
        # Validate first record structure
        sample_record = dataset[0]
        required_fields = ['age', 'bmi', 'bloodGlucose', 'hba1c', 'diabetesType']
        
        for field in required_fields:
            if field not in sample_record:
                print(f"❌ Missing required field: {field}")
                return False
        
        print(f"📊 Validated dataset with {len(dataset)} records")
        return True
        
    except Exception as e:
        print(f"❌ Dataset validation error: {e}")
        return False


def extract_patient_data(data):
    """Extract and normalize patient data from IPFS dataset"""
    try:
        # Handle both wrapped and direct dataset formats
        if isinstance(data, dict) and 'data' in data:
            patient_records = data['data']
            metadata = data.get('metadata', {})
            print(f"📋 Dataset metadata: {metadata.get('title', 'Unknown')}")
            print(f"📅 Generated: {metadata.get('generatedAt', 'Unknown')}")
        else:
            patient_records = data
        
        normalized_data = []
        
        for record in patient_records:
            # Normalize field names to match our analysis functions
            normalized_record = {
                'patientId': record.get('patientId', f"PAT-{len(normalized_data):06d}"),
                'age': record.get('age', 0),
                'gender': record.get('gender', 'unknown'),
                'bmi': record.get('bmi', 0),
                'bloodPressureSystolic': record.get('bloodPressure', {}).get('systolic', 
                                                   record.get('bloodPressureSystolic', 120)),
                'bloodPressureDiastolic': record.get('bloodPressure', {}).get('diastolic',
                                                    record.get('bloodPressureDiastolic', 80)),
                'glucoseLevel': record.get('bloodGlucose', record.get('glucoseLevel', 100)),
                'hba1c': record.get('hba1c', 5.0),
                'cholesterolTotal': record.get('cholesterol', {}).get('total',
                                             record.get('cholesterolTotal', 200)),
                'hdlCholesterol': record.get('cholesterol', {}).get('hdl',
                                           record.get('hdlCholesterol', 50)),
                'ldlCholesterol': record.get('cholesterol', {}).get('ldl',
                                           record.get('ldlCholesterol', 100)),
                'smokingStatus': record.get('lifestyle', {}).get('smokingStatus',
                                          record.get('smokingStatus', 'never')),
                'exerciseHoursPerWeek': record.get('lifestyle', {}).get('exerciseFrequency',
                                                 record.get('exerciseHoursPerWeek', 3)),
                'diabetesType': record.get('diabetesType', 'none'),
                'familyHistory': record.get('familyHistory', False),
                'medications': record.get('medications', []),
                'complications': record.get('complications', []),
                'timestamp': record.get('timestamp', datetime.now().isoformat())
            }
            normalized_data.append(normalized_record)
        
        print(f"✅ Normalized {len(normalized_data)} patient records")
        return normalized_data
        
    except Exception as e:
        print(f"❌ Error extracting patient data: {e}")
        return []


def create_sample_data(sample_size):
    """Create sample diabetes patient data for demo purposes"""
    print(f"🔄 Generating {sample_size} sample patient records...")
    
    sample_data = []
    diabetes_types = ['none', 'type1', 'type2', 'gestational']
    genders = ['male', 'female']
    smoking_statuses = ['never', 'former', 'current']
    
    for i in range(sample_size):
        # Generate realistic correlated data
        age = random.randint(18, 80)
        is_diabetic = random.random() < 0.15  # 15% diabetes rate
        
        if is_diabetic:
            diabetes_type = random.choice(['type1', 'type2'])
            glucose_base = random.randint(140, 250)
            hba1c_base = random.uniform(7.0, 11.0)
            bmi_adjustment = random.uniform(1.1, 1.4)
        else:
            diabetes_type = 'none'
            glucose_base = random.randint(70, 125)
            hba1c_base = random.uniform(4.5, 6.0)
            bmi_adjustment = 1.0
        
        base_bmi = random.uniform(18.5, 30.0)
        bmi = base_bmi * bmi_adjustment
        
        patient = {
            'patientId': f'PAT-{i:06d}',
            'age': age,
            'gender': random.choice(genders),
            'bmi': round(bmi, 1),
            'bloodPressureSystolic': random.randint(110, 160),
            'bloodPressureDiastolic': random.randint(70, 100),
            'glucoseLevel': glucose_base,
            'hba1c': round(hba1c_base, 1),
            'cholesterolTotal': random.randint(150, 280),
            'hdlCholesterol': random.randint(30, 80),
            'ldlCholesterol': random.randint(80, 200),
            'smokingStatus': random.choice(smoking_statuses),
            'exerciseHoursPerWeek': random.randint(0, 10),
            'diabetesType': diabetes_type,
            'familyHistory': random.random() < 0.3,
            'medications': [],
            'complications': [],
            'timestamp': datetime.now().isoformat()
        }
        sample_data.append(patient)
    
    print(f"✅ Generated {len(sample_data)} sample records")
    return sample_data


def fetch_training_data(input_path=None):
    """Fetch diabetes patient data from local file, IPFS CID, or create sample data"""
    if input_path:
        # Check if it's a local file path
        if os.path.exists(input_path) or input_path.endswith('.json'):
            # Try to load as local file
            local_data = load_local_dataset(input_path)
            if local_data:
                return extract_patient_data(local_data)
            else:
                print("⚠️ Local file loading failed, checking if it's an IPFS CID...")
        
        # If not a local file or loading failed, try as IPFS CID
        if not input_path.endswith('.json'):
            print(f"🔄 Treating input as IPFS CID: {input_path}")
            ipfs_data = fetch_dataset_from_ipfs(input_path)
            if ipfs_data:
                return extract_patient_data(ipfs_data)
            else:
                print("⚠️ IPFS fetch also failed, falling back to sample data...")
        
        # If everything fails, use sample data
        return create_sample_data(SAMPLE_SIZE)
    else:
        print("📊 No input provided, using sample data for demo...")
        return create_sample_data(SAMPLE_SIZE)


def analyze_data(patient_data):
    """Analyze the diabetes patient dataset"""
    total_patients = len(patient_data)
    
    # Count diabetes types
    diabetes_counts = {'none': 0, 'type1': 0, 'type2': 0, 'gestational': 0}
    high_risk_count = 0
    
    for patient in patient_data:
        diabetes_type = patient.get('diabetesType', 'none')
        diabetes_counts[diabetes_type] = diabetes_counts.get(diabetes_type, 0) + 1
        
        # High risk factors: BMI > 30, glucose > 125, age > 45
        if (patient.get('bmi', 0) > 30 or 
            patient.get('glucoseLevel', 0) > 125 or 
            patient.get('age', 0) > 45):
            high_risk_count += 1
    
    analysis = {
        'total_patients': total_patients,
        'diabetes_distribution': diabetes_counts,
        'high_risk_patients': high_risk_count,
        'high_risk_percentage': (high_risk_count / total_patients) * 100 if total_patients > 0 else 0
    }
    
    return analysis


def simple_prediction_rules(patient_data):
    """Apply simple rule-based prediction model"""
    predictions = []
    correct_predictions = 0
    
    for patient in patient_data:
        # Simple rule-based prediction
        risk_score = 0
        
        # Age factor
        if patient.get('age', 0) > 45:
            risk_score += 2
        
        # BMI factor
        if patient.get('bmi', 0) > 30:
            risk_score += 2
        elif patient.get('bmi', 0) > 25:
            risk_score += 1
        
        # Glucose factor
        if patient.get('glucoseLevel', 0) > 125:
            risk_score += 3
        elif patient.get('glucoseLevel', 0) > 100:
            risk_score += 1
        
        # HbA1c factor
        if patient.get('hba1c', 0) > 6.5:
            risk_score += 3
        elif patient.get('hba1c', 0) > 5.7:
            risk_score += 1
        
        # Family history
        if patient.get('familyHistory', False):
            risk_score += 1
        
        # Predict based on risk score
        predicted_diabetes = 'type2' if risk_score >= 5 else 'none'
        actual_diabetes = patient.get('diabetesType', 'none')
        
        # Simplify actual for comparison (type1 -> type2 for this simple model)
        actual_simplified = 'type2' if actual_diabetes in ['type1', 'type2'] else 'none'
        
        is_correct = predicted_diabetes == actual_simplified
        if is_correct:
            correct_predictions += 1
        
        prediction = {
            'patient_id': patient.get('patientId', 'Unknown'),
            'predicted': predicted_diabetes,
            'actual': actual_diabetes,
            'correct': is_correct,
            'risk_score': risk_score
        }
        predictions.append(prediction)
    
    accuracy = (correct_predictions / len(patient_data)) * 100 if patient_data else 0
    
    return {
        'predictions': predictions[:10],  # Show first 10 for sample
        'accuracy': accuracy,
        'correct_predictions': correct_predictions,
        'total_predictions': len(patient_data)
    }


def save_results(analysis, prediction_results, output_dir, input_source=None):
    """Save analysis and prediction results to organized output directory"""
    try:
        # Create comprehensive results
        results = {
            'training_timestamp': datetime.now().isoformat(),
            'input_source': input_source or 'sample_data',
            'data_analysis': analysis,
            'prediction_results': prediction_results,
            'model_type': 'rule-based-classifier',
            'notes': 'Simple demo without heavy ML dependencies',
            'output_directory': str(output_dir)
        }
        
        # Save main results file
        results_file = output_dir / 'training_results.json'
        with open(results_file, 'w') as f:
            json.dump(results, f, indent=2)
        
        # Save detailed predictions
        predictions_file = output_dir / 'detailed_predictions.json'
        with open(predictions_file, 'w') as f:
            json.dump(prediction_results['predictions'], f, indent=2)
        
        # Save analysis summary
        analysis_file = output_dir / 'data_analysis.json'
        with open(analysis_file, 'w') as f:
            json.dump(analysis, f, indent=2)
        
        # Create human-readable summary
        summary_file = output_dir / 'training_summary.txt'
        with open(summary_file, 'w') as f:
            f.write("=== Diabetes Prediction Model Training Summary ===\n\n")
            f.write(f"Training Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
            f.write(f"Input Source: {input_source or 'Generated sample data'}\n")
            f.write(f"Total Patients: {analysis['total_patients']}\n")
            f.write(f"Model Accuracy: {prediction_results['accuracy']:.1f}%\n")
            f.write(f"Correct Predictions: {prediction_results['correct_predictions']}/{prediction_results['total_predictions']}\n\n")
            
            f.write("Diabetes Distribution:\n")
            for dtype, count in analysis['diabetes_distribution'].items():
                percentage = (count / analysis['total_patients']) * 100
                f.write(f"  {dtype}: {count} patients ({percentage:.1f}%)\n")
            
            f.write(f"\nHigh-risk Patients: {analysis['high_risk_patients']} ({analysis['high_risk_percentage']:.1f}%)\n\n")
            
            f.write("Sample Predictions:\n")
            for pred in prediction_results['predictions'][:10]:
                status = "✅ Correct" if pred['correct'] else "❌ Incorrect"
                f.write(f"  {status} - {pred['patient_id']}: predicted {pred['predicted']}, actual {pred['actual']}\n")
        
        print(f"✅ Results saved to: {output_dir}")
        print(f"   📄 Main results: {results_file}")
        print(f"   📊 Detailed predictions: {predictions_file}")
        print(f"   📈 Data analysis: {analysis_file}")
        print(f"   📝 Summary report: {summary_file}")
        
        return True
        
    except Exception as e:
        print(f"❌ Error saving results: {e}")
        return False


def main():
    """Main function to train diabetes prediction model with flexible input sources"""
    print("=== Diabetes Prediction Model Training ===")
    print("🧬 Flexible ML training with offline and IPFS support")
    
    # Get input path from command line argument
    input_path = sys.argv[1] if len(sys.argv) > 1 else None
    
    if not input_path:
        print("\n💡 Usage:")
        print("   python train_model.py <input_file_or_cid>")
        print("   Examples:")
        print("     python train_model.py dataset.json              # Local JSON file")
        print("     python train_model.py /path/to/dataset.json     # Full path to JSON file")
        print("     python train_model.py QmYourDatasetCIDHere      # IPFS CID")
        print("   Running with sample data for demonstration...\n")
    
    # Create output directory for this training run
    output_dir = create_output_directory()
    print(f"📁 Output directory created: {output_dir}")
    
    # Fetch training data from specified source or create sample data
    data = fetch_training_data(input_path)
    
    if not data:
        print("❌ No training data available. Exiting.")
        return
    
    print(f"📊 Dataset size: {len(data)} patients")
    
    # Copy input file to output directory for reference (if it's a local file)
    if input_path and os.path.exists(input_path):
        try:
            import shutil
            input_copy = output_dir / f"input_dataset_{os.path.basename(input_path)}"
            shutil.copy2(input_path, input_copy)
            print(f"📋 Input file copied to: {input_copy}")
        except Exception as e:
            print(f"⚠️ Could not copy input file: {e}")
    
    # Analyze data
    analysis = analyze_data(data)
    
    print("\n📋 Dataset Analysis:")
    print(f"   Total patients: {analysis['total_patients']}")
    print(f"   Diabetes distribution: {analysis['diabetes_distribution']}")
    print(f"   High-risk patients: {analysis['high_risk_patients']} ({analysis['high_risk_percentage']:.1f}%)")
    
    # Apply simple prediction model
    prediction_results = simple_prediction_rules(data)
    
    print("\n" + "=" * 50)
    print("🎯 PREDICTION RESULTS")
    print("=" * 50)
    print(f"🏆 Model Accuracy: {prediction_results['accuracy']:.1f}%")
    print(f"✅ Correct predictions: {prediction_results['correct_predictions']}/{prediction_results['total_predictions']}")
    
    print("\n📝 Sample Predictions:")
    for pred in prediction_results['predictions']:
        status = "✅" if pred['correct'] else "❌"
        print(f"   {status} {pred['patient_id']}: {pred['predicted']} (actual: {pred['actual']})")
    
    # Save results to organized output directory
    save_results(analysis, prediction_results, output_dir, input_path)
    
    print("\n🎉 Training completed successfully!")
    print(f"📁 All outputs saved to: {output_dir}")
    if input_path:
        print(f"📋 Input source: {input_path}")
    print("\n💡 Next steps:")
    print("   1. Review results in the output directory")
    print("   2. Check training_summary.txt for human-readable report")
    print("   3. Use training_results.json for programmatic analysis")
    print("   4. Generate more datasets using the dataset generator")
    print("   5. Train with different input files to compare results")


if __name__ == "__main__":
    main()
