import React, { useState } from "react";
import { ScrollView, StyleSheet, Text, TouchableOpacity, View, SafeAreaView } from "react-native";
import molecules from "@/data/molecules";
import { useRouter } from "expo-router";
const CATEGORY_ORDER = ["Carbohydrates","TCA Cycle","Amino Acids","Lipids","Cofactors"];
function groupByCategory(mols) { const groups = {}; for (const mol of mols) { if (!groups[mol.category]) groups[mol.category] = []; groups[mol.category].push(mol); } return groups; }
const grouped = groupByCategory(molecules);
const orderedCategories = [...CATEGORY_ORDER.filter((c) => grouped[c]),...Object.keys(grouped).filter((c) => !CATEGORY_ORDER.includes(c))];
const initialExpanded = {};
for (const c of orderedCategories) { initialExpanded[c] = true; }
export default function MoleculesScreen() {
  const router = useRouter();
  const [expandedCategories, setExpandedCategories] = useState(initialExpanded);
  function toggleCategory(category) { setExpandedCategories((prev) => ({ ...prev, [category]: !prev[category] })); }
  return (
    <SafeAreaView style={styles.safe}>
      <ScrollView style={styles.scroll} contentContainerStyle={styles.container}>
        <Text style={styles.screenTitle}>Molecule Library</Text>
        <Text style={styles.screenSubtitle}>{molecules.length} molecules · tap any to study</Text>
        {orderedCategories.map((category) => {
          const mols = grouped[category];
          const isExpanded = expandedCategories[category];
          return (
            <View key={category} style={styles.categoryBlock}>
              <TouchableOpacity style={styles.categoryHeader} onPress={() => toggleCategory(category)} activeOpacity={0.7}>
                <Text style={styles.categoryTitle}>{category}</Text>
                <View style={styles.categoryMeta}>
                  <Text style={styles.categoryCount}>{mols.length}</Text>
                  <Text style={styles.chevron}>{isExpanded ? "?" : "?"}</Text>
                </View>
              </TouchableOpacity>
              {isExpanded && mols.map((mol, index) => (
                <TouchableOpacity key={mol.id} style={[styles.molRow, index === mols.length - 1 && styles.molRowLast]} activeOpacity={0.6} onPress={() => router.push("/molecule/" + mol.id)}>
                  <View style={styles.molInfo}>
                    <Text style={styles.molName}>{mol.name}</Text>
                    <Text style={styles.molFormula}>{mol.formula}</Text>
                  </View>
                  <View style={styles.molRight}>
                    {mol.usmleFlag && (<View style={styles.usmleTag}><Text style={styles.usmleTagText}>USMLE</Text></View>)}
                    <Text style={styles.molChevron}>›</Text>
                  </View>
                </TouchableOpacity>
              ))}
            </View>
          );
        })}
      </ScrollView>
    </SafeAreaView>
  );
}
const styles = StyleSheet.create({
  safe: { flex: 1, backgroundColor: "#f8f8f6" },
  scroll: { flex: 1 },
  container: { padding: 16, paddingBottom: 40 },
  screenTitle: { fontSize: 28, fontWeight: "700", color: "#1a1a1a", marginBottom: 4 },
  screenSubtitle: { fontSize: 14, color: "#888", marginBottom: 24 },
  categoryBlock: { marginBottom: 16, borderRadius: 12, backgroundColor: "#fff", overflow: "hidden", shadowColor: "#000", shadowOffset: { width: 0, height: 1 }, shadowOpacity: 0.06, shadowRadius: 4, elevation: 2 },
  categoryHeader: { flexDirection: "row", alignItems: "center", justifyContent: "space-between", paddingHorizontal: 16, paddingVertical: 14, backgroundColor: "#f0f0ee" },
  categoryTitle: { fontSize: 16, fontWeight: "600", color: "#1a1a1a" },
  categoryMeta: { flexDirection: "row", alignItems: "center", gap: 8 },
  categoryCount: { fontSize: 13, color: "#888", fontWeight: "500" },
  chevron: { fontSize: 11, color: "#888" },
  molRow: { flexDirection: "row", alignItems: "center", justifyContent: "space-between", paddingHorizontal: 16, paddingVertical: 12, borderTopWidth: 1, borderTopColor: "#f0f0ee" },
  molRowLast: {},
  molInfo: { flex: 1, gap: 2 },
  molName: { fontSize: 15, fontWeight: "500", color: "#1a1a1a" },
  molFormula: { fontSize: 12, color: "#888", fontFamily: "monospace" },
  molRight: { flexDirection: "row", alignItems: "center", gap: 8 },
  usmleTag: { backgroundColor: "#e8f4fd", borderRadius: 4, paddingHorizontal: 6, paddingVertical: 2 },
  usmleTagText: { fontSize: 10, fontWeight: "600", color: "#1a6fa8" },
  molChevron: { fontSize: 18, color: "#ccc", fontWeight: "300" },
});



