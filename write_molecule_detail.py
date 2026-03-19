import os

content = r"""import { MoleculeRenderer } from "@/components/molecules/MoleculeRenderer";
import molecules from "@/data/molecules";
import { Stack, useLocalSearchParams, useRouter } from "expo-router";
import React, { useState } from "react";
import { SafeAreaView, ScrollView, StyleSheet, Text, TouchableOpacity, View } from "react-native";

import GlucoseFischer from "@/assets/projections/glucose-fischer.svg";
import GalactoseFischer from "@/assets/projections/galactose-fischer.svg";
import MannoseFischer from "@/assets/projections/mannose-fischer.svg";
import FructoseFischer from "@/assets/projections/fructose-fischer.svg";
import RiboseFischer from "@/assets/projections/ribose-fischer.svg";
import DeoxyriboseFischer from "@/assets/projections/deoxyribose-fischer.svg";
import G6pFischer from "@/assets/projections/glucose-6-phosphate-fischer.svg";
import F6pFischer from "@/assets/projections/fructose-6-phosphate-fischer.svg";
import F16bpFischer from "@/assets/projections/fructose-16bp-fischer.svg";
import DhapStructural from "@/assets/projections/dhap-structural.svg";
import G3pStructural from "@/assets/projections/g3p-structural.svg";
import PyruvatStructural from "@/assets/projections/pyruvate-structural.svg";
import LactateStructural from "@/assets/projections/lactate-structural.svg";
import OxaloacetateStructural from "@/assets/projections/oxaloacetate-structural.svg";
import AcetylCoaStructural from "@/assets/projections/acetyl-coa-structural.svg";
import CitrateStructural from "@/assets/projections/citrate-structural.svg";
import IsocitrateStructural from "@/assets/projections/isocitrate-structural.svg";
import AlphaKgStructural from "@/assets/projections/alpha-ketoglutarate-structural.svg";
import SuccinylCoaStructural from "@/assets/projections/succinyl-coa-structural.svg";
import SuccinateStructural from "@/assets/projections/succinate-structural.svg";
import FumarateStructural from "@/assets/projections/fumarate-structural.svg";
import MalateStructural from "@/assets/projections/malate-structural.svg";

const FISCHER_COMPONENTS = {
  "glucose": GlucoseFischer,
  "glucose-6-phosphate": G6pFischer,
  "fructose-6-phosphate": F6pFischer,
  "fructose-1-6-bisphosphate": F16bpFischer,
  "galactose": GalactoseFischer,
  "mannose": MannoseFischer,
  "ribose": RiboseFischer,
  "deoxyribose": DeoxyriboseFischer,
  "fructose": FructoseFischer,
  "dhap": DhapStructural,
  "glyceraldehyde-3-phosphate": G3pStructural,
  "pyruvate": PyruvatStructural,
  "lactate": LactateStructural,
  "oxaloacetate": OxaloacetateStructural,
  "acetyl-coa": AcetylCoaStructural,
  "citrate": CitrateStructural,
  "isocitrate": IsocitrateStructural,
  "alpha-ketoglutarate": AlphaKgStructural,
  "succinyl-coa": SuccinylCoaStructural,
  "succinate": SuccinateStructural,
  "fumarate": FumarateStructural,
  "malate": MalateStructural,
};

function FischerProjection({ moleculeId }) {
  const SvgComponent = FISCHER_COMPONENTS[moleculeId];
  if (!SvgComponent) return <Text style={{ color: "#aaa", fontSize: 14 }}>No projection available.</Text>;
  return <SvgComponent width={260} height={380} />;
}

export default function MoleculeDetailScreen() {
  const { id } = useLocalSearchParams();
  const router = useRouter();
  const mol = molecules.find((m) => m.id === id);
  const hasFischer = !!FISCHER_COMPONENTS[id];
  const [view, setView] = useState("skeletal");

  if (!mol) {
    return (
      <SafeAreaView style={styles.safe}>
        <Stack.Screen options={{ headerShown: false }} />
        <View style={styles.notFound}>
          <Text style={styles.notFoundText}>Molecule not found.</Text>
          <TouchableOpacity onPress={() => router.back()}>
            <Text style={styles.backLink}>Back</Text>
          </TouchableOpacity>
        </View>
      </SafeAreaView>
    );
  }

  return (
    <SafeAreaView style={styles.safe}>
      <Stack.Screen options={{ headerShown: false }} />
      <ScrollView contentContainerStyle={styles.container}>
        <TouchableOpacity style={styles.backBtn} onPress={() => router.back()}>
          <Text style={styles.backBtnText}>Back to Molecule Library</Text>
        </TouchableOpacity>

        <View style={styles.header}>
          <Text style={styles.molName}>{mol.name}</Text>
          <Text style={styles.molFormula}>{mol.formula}</Text>
          {mol.iupacName && <Text style={styles.molIupac}>{mol.iupacName}</Text>}
          {mol.usmleFlag && (
            <View style={styles.usmleTag}>
              <Text style={styles.usmleTagText}>High-yield USMLE</Text>
            </View>
          )}
        </View>

        <View style={styles.structureCard}>
          {hasFischer && (
            <View style={styles.toggleRow}>
              <TouchableOpacity
                style={[styles.toggleBtn, view === "skeletal" && styles.toggleBtnActive]}
                onPress={() => setView("skeletal")}
              >
                <Text style={[styles.toggleBtnText, view === "skeletal" && styles.toggleBtnTextActive]}>
                  Skeletal
                </Text>
              </TouchableOpacity>
              <TouchableOpacity
                style={[styles.toggleBtn, view === "fischer" && styles.toggleBtnActive]}
                onPress={() => setView("fischer")}
              >
                <Text style={[styles.toggleBtnText, view === "fischer" && styles.toggleBtnTextActive]}>
                  Fischer
                </Text>
              </TouchableOpacity>
            </View>
          )}
          <View style={styles.structureContainer}>
            {view === "skeletal" ? (
              <MoleculeRenderer smiles={mol.smiles} size={280} />
            ) : (
              <FischerProjection moleculeId={id} />
            )}
          </View>
        </View>

        {mol.clinicalNote && (
          <View style={styles.infoCard}>
            <Text style={styles.infoCardTitle}>Clinical relevance</Text>
            <Text style={styles.infoCardBody}>{mol.clinicalNote}</Text>
          </View>
        )}

        {mol.pathways && mol.pathways.length > 0 && (
          <View style={styles.infoCard}>
            <Text style={styles.infoCardTitle}>Appears in</Text>
            <View style={styles.tagRow}>
              {mol.pathways.map((p) => (
                <View key={p} style={styles.pathwayTag}>
                  <Text style={styles.pathwayTagText}>{p}</Text>
                </View>
              ))}
            </View>
          </View>
        )}

        <View style={styles.infoCard}>
          <Text style={styles.infoCardTitle}>Classification</Text>
          <Text style={styles.infoCardBody}>
            {mol.category}{mol.subcategory ? " - " + mol.subcategory : ""}
          </Text>
        </View>

      </ScrollView>
    </SafeAreaView>
  );
}

const styles = StyleSheet.create({
  safe: { flex: 1, backgroundColor: "#f8f8f6" },
  container: { padding: 16, paddingBottom: 48 },
  notFound: { flex: 1, alignItems: "center", justifyContent: "center" },
  notFoundText: { fontSize: 16, color: "#888" },
  backLink: { fontSize: 15, color: "#1a6fa8" },
  backBtn: { marginBottom: 16 },
  backBtnText: { fontSize: 14, color: "#1a6fa8", fontWeight: "500" },
  header: { marginBottom: 20 },
  molName: { fontSize: 26, fontWeight: "700", color: "#1a1a1a", marginBottom: 4 },
  molFormula: { fontSize: 14, color: "#888", fontFamily: "monospace", marginBottom: 2 },
  molIupac: { fontSize: 13, color: "#aaa", fontStyle: "italic", marginBottom: 8 },
  usmleTag: {
    alignSelf: "flex-start",
    backgroundColor: "#e8f4fd",
    borderRadius: 6,
    paddingHorizontal: 10,
    paddingVertical: 4,
  },
  usmleTagText: { fontSize: 12, fontWeight: "600", color: "#1a6fa8" },
  structureCard: {
    backgroundColor: "#fff",
    borderRadius: 12,
    marginBottom: 16,
    overflow: "hidden",
    shadowColor: "#000",
    shadowOffset: { width: 0, height: 1 },
    shadowOpacity: 0.06,
    shadowRadius: 4,
    elevation: 2,
  },
  toggleRow: { flexDirection: "row", borderBottomWidth: 1, borderBottomColor: "#f0f0ee" },
  toggleBtn: { flex: 1, paddingVertical: 12, alignItems: "center" },
  toggleBtnActive: { borderBottomWidth: 2, borderBottomColor: "#1a6fa8" },
  toggleBtnText: { fontSize: 14, fontWeight: "500", color: "#888" },
  toggleBtnTextActive: { color: "#1a6fa8" },
  structureContainer: {
    alignItems: "center",
    justifyContent: "center",
    padding: 16,
    minHeight: 300,
  },
  infoCard: {
    backgroundColor: "#fff",
    borderRadius: 12,
    padding: 16,
    marginBottom: 16,
    shadowColor: "#000",
    shadowOffset: { width: 0, height: 1 },
    shadowOpacity: 0.06,
    shadowRadius: 4,
    elevation: 2,
  },
  infoCardTitle: {
    fontSize: 12,
    fontWeight: "600",
    color: "#888",
    textTransform: "uppercase",
    letterSpacing: 0.5,
    marginBottom: 8,
  },
  infoCardBody: { fontSize: 15, color: "#1a1a1a", lineHeight: 22 },
  tagRow: { flexDirection: "row", flexWrap: "wrap", gap: 8 },
  pathwayTag: {
    backgroundColor: "#f0f0ee",
    borderRadius: 6,
    paddingHorizontal: 10,
    paddingVertical: 4,
  },
  pathwayTagText: { fontSize: 12, color: "#444", fontWeight: "500" },
});
"""

path = os.path.join("app", "molecule", "[id].tsx")
with open(path, "w", encoding="utf-8") as f:
    f.write(content)
print(f"Written: {path}")