"use client";
import { useState } from "react";
import { motion } from "framer-motion";

interface DiabetesPatientData {
  patientId: string;
  age: number;
  gender: string;
  bmi: number;
  bloodGlucose: number;
  hba1c: number;
  bloodPressure: {
    systolic: number;
    diastolic: number;
  };
  cholesterol: {
    total: number;
    ldl: number;
    hdl: number;
  };
  diabetesType: string;
  diagnosisDate: string;
  medications: string[];
  complications: string[];
  lifestyle: {
    smokingStatus: string;
    exerciseFrequency: string;
    dietType: string;
  };
}

interface DatasetMetadata {
  title: string;
  description: string;
  version: string;
  generatedAt: string;
  recordCount: number;
  parameters: {
    demographics: {
      ageRange: [number, number];
      genderDistribution: { male: number; female: number };
    };
    medicalConditions: {
      diabetesTypes: string[];
      complicationRate: number;
    };
  };
}

class DiabetesDatasetGenerator {
  generatePatientId(): string {
    return `PAT-${Math.random().toString(36).substr(2, 9).toUpperCase()}`;
  }

  generateAge(): number {
    return Math.floor(Math.random() * 50) + 30;
  }

  generateGender(): string {
    return Math.random() < 0.52 ? "female" : "male";
  }

  generateBMI(diabetesType: string): number {
    if (diabetesType === "type2") {
      return 25 + Math.random() * 15; // 25-40 BMI range
    } else if (diabetesType === "type1") {
      return 18 + Math.random() * 12; // 18-30 BMI range
    }
    return 20 + Math.random() * 10; // 20-30 for non-diabetic
  }

  generateBloodGlucose(diabetesType: string): number {
    if (diabetesType === "type1") {
      return 150 + Math.random() * 200; // 150-350 mg/dL
    } else if (diabetesType === "type2") {
      return 120 + Math.random() * 180; // 120-300 mg/dL
    }
    return 70 + Math.random() * 50; // 70-120 mg/dL normal
  }

  generateHbA1c(diabetesType: string): number {
    if (diabetesType === "type1") {
      return 7.0 + Math.random() * 4.0; // 7.0-11.0%
    } else if (diabetesType === "type2") {
      return 6.5 + Math.random() * 3.5; // 6.5-10.0%
    }
    return 4.0 + Math.random() * 1.5; // 4.0-5.5% normal
  }

  generateDiabetesType(): string {
    const rand = Math.random();
    if (rand < 0.05) return "type1";
    if (rand < 0.85) return "type2";
    return "gestational";
  }

  generateDataset(count: number): {
    data: DiabetesPatientData[];
    metadata: DatasetMetadata;
  } {
    const data: DiabetesPatientData[] = [];

    for (let i = 0; i < count; i++) {
      const diabetesType = this.generateDiabetesType();
      const age = this.generateAge();
      const gender = this.generateGender();

      const patient: DiabetesPatientData = {
        patientId: this.generatePatientId(),
        age,
        gender,
        bmi: this.generateBMI(diabetesType),
        bloodGlucose: this.generateBloodGlucose(diabetesType),
        hba1c: this.generateHbA1c(diabetesType),
        bloodPressure: {
          systolic: 110 + Math.random() * 50,
          diastolic: 70 + Math.random() * 30,
        },
        cholesterol: {
          total: 150 + Math.random() * 100,
          ldl: 70 + Math.random() * 80,
          hdl: 35 + Math.random() * 30,
        },
        diabetesType,
        diagnosisDate: new Date(
          Date.now() - Math.random() * 10 * 365 * 24 * 60 * 60 * 1000
        )
          .toISOString()
          .split("T")[0],
        medications: this.generateMedications(diabetesType),
        complications: this.generateComplications(diabetesType),
        lifestyle: {
          smokingStatus:
            Math.random() < 0.2
              ? "smoker"
              : Math.random() < 0.3
              ? "former"
              : "never",
          exerciseFrequency: ["none", "light", "moderate", "vigorous"][
            Math.floor(Math.random() * 4)
          ],
          dietType: ["standard", "low-carb", "mediterranean", "vegetarian"][
            Math.floor(Math.random() * 4)
          ],
        },
      };

      data.push(patient);
    }

    const metadata: DatasetMetadata = {
      title: "Synthetic Diabetes Patient Dataset",
      description:
        "AI-generated diabetes patient data for ML training and research",
      version: "1.0.0",
      generatedAt: new Date().toISOString(),
      recordCount: count,
      parameters: {
        demographics: {
          ageRange: [30, 80],
          genderDistribution: { male: 48, female: 52 },
        },
        medicalConditions: {
          diabetesTypes: ["type1", "type2", "gestational"],
          complicationRate: 0.3,
        },
      },
    };

    return { data, metadata };
  }

  private generateMedications(diabetesType: string): string[] {
    const meds: string[] = [];
    if (diabetesType === "type1") {
      meds.push("insulin");
    } else if (diabetesType === "type2") {
      const type2Meds = ["metformin", "glipizide", "insulin", "sitagliptin"];
      meds.push(...type2Meds.filter(() => Math.random() < 0.6));
    }
    return meds;
  }

  private generateComplications(diabetesType: string): string[] {
    const complications = [
      "neuropathy",
      "retinopathy",
      "nephropathy",
      "cardiovascular",
    ];
    return complications.filter(() => Math.random() < 0.2);
  }
}

export const DatasetGenerator = () => {
  const [isGenerating, setIsGenerating] = useState(false);
  const [recordCount, setRecordCount] = useState(100);
  const [generatedData, setGeneratedData] = useState<{
    data: DiabetesPatientData[];
    metadata: DatasetMetadata;
  } | null>(null);

  const generator = new DiabetesDatasetGenerator();

  const handleGenerate = async () => {
    setIsGenerating(true);

    // Simulate generation delay for better UX
    await new Promise((resolve) => setTimeout(resolve, 1000));

    const result = generator.generateDataset(recordCount);
    setGeneratedData(result);
    setIsGenerating(false);
  };

  const handleDownload = () => {
    if (!generatedData) return;

    const dataStr = JSON.stringify(generatedData, null, 2);
    const dataBlob = new Blob([dataStr], { type: "application/json" });
    const url = URL.createObjectURL(dataBlob);

    const link = document.createElement("a");
    link.href = url;
    link.download = `diabetes-dataset-${recordCount}-records-${
      new Date().toISOString().split("T")[0]
    }.json`;
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
    URL.revokeObjectURL(url);
  };

  const handleReset = () => {
    setGeneratedData(null);
  };

  return (
    <div className="p-6 border rounded-lg bg-white shadow-sm">
      <div className="flex justify-between items-center pb-4 border-b">
        <div>
          <h3 className="text-xl font-semibold text-gray-900">
            Dataset Generator
          </h3>
          <p className="text-sm text-gray-500 mt-1">
            Generate synthetic diabetes patient datasets for ML training
          </p>
        </div>
      </div>

      <div className="mt-6 space-y-4">
        {!generatedData ? (
          <>
            <div className="flex flex-col space-y-2">
              <label className="text-sm font-medium text-gray-700">
                Number of Records
              </label>
              <input
                type="number"
                min="1"
                max="10000"
                value={recordCount}
                onChange={(e) =>
                  setRecordCount(Math.max(1, parseInt(e.target.value) || 1))
                }
                className="w-32 px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
                disabled={isGenerating}
              />
            </div>

            <motion.button
              whileHover={{ scale: 1.02 }}
              whileTap={{ scale: 0.98 }}
              onClick={handleGenerate}
              disabled={isGenerating}
              className={`w-full px-6 py-3 rounded-lg border-2 transition-all ${
                isGenerating
                  ? "bg-gray-200 border-gray-200 text-gray-400 cursor-not-allowed"
                  : "border-black bg-black text-white hover:bg-white hover:text-black"
              }`}
            >
              {isGenerating ? "Generating Dataset..." : "Generate Dataset"}
            </motion.button>
          </>
        ) : (
          <div className="space-y-4">
            <div className="bg-green-50 p-4 rounded-lg border border-green-200">
              <h4 className="text-green-800 font-medium">
                ✅ Dataset Generated Successfully!
              </h4>
              <div className="mt-2 text-sm text-green-700">
                <p>Records: {generatedData.data.length}</p>
                <p>
                  Generated:{" "}
                  {new Date(
                    generatedData.metadata.generatedAt
                  ).toLocaleString()}
                </p>
                <p>
                  File size: ~
                  {Math.round(JSON.stringify(generatedData).length / 1024)} KB
                </p>
              </div>
            </div>

            <div className="bg-gray-50 p-4 rounded-lg">
              <h4 className="text-sm font-medium text-gray-900 mb-2">
                Sample Record:
              </h4>
              <pre className="text-xs bg-white p-3 rounded border overflow-x-auto">
                {JSON.stringify(generatedData.data[0], null, 2)}
              </pre>
            </div>

            <div className="flex gap-3">
              <motion.button
                whileHover={{ scale: 1.02 }}
                whileTap={{ scale: 0.98 }}
                onClick={handleDownload}
                className="flex-1 px-6 py-3 rounded-lg border-2 border-green-600 bg-green-600 text-white hover:bg-white hover:text-green-600 transition-all"
              >
                📥 Download Dataset
              </motion.button>

              <motion.button
                whileHover={{ scale: 1.02 }}
                whileTap={{ scale: 0.98 }}
                onClick={handleReset}
                className="flex-1 px-6 py-3 rounded-lg border-2 border-gray-400 text-gray-600 hover:bg-gray-400 hover:text-white transition-all"
              >
                🔄 Generate New
              </motion.button>
            </div>
          </div>
        )}
      </div>
    </div>
  );
};
