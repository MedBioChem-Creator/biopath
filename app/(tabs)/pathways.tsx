import { useRouter } from "expo-router";
import React from "react";
import { SafeAreaView, ScrollView, StyleSheet, Text, TouchableOpacity } from "react-native";

const PATHWAYS = [
  {
    id: "glycolysis",
    name: "Glycolysis",
    subtitle: "10 steps · 11 metabolites",
    category: "Carbohydrate Metabolism",
    route: "/pathway/glycolysis-quiz",
  },
];

export default function PathwaysScreen() {
  const router = useRouter();
  return (
    <SafeAreaView style={styles.safe}>
      <ScrollView contentContainerStyle={styles.container}>
        <Text style={styles.title}>Pathways</Text>
        <Text style={styles.subtitle}>Tap a pathway to start the quiz</Text>
        {PATHWAYS.map((p) => (
          <TouchableOpacity
            key={p.id}
            style={styles.card}
            activeOpacity={0.7}
            onPress={() => router.push(p.route as any)}
          >
            <Text style={styles.category}>{p.category}</Text>
            <Text style={styles.name}>{p.name}</Text>
            <Text style={styles.detail}>{p.subtitle}</Text>
          </TouchableOpacity>
        ))}
      </ScrollView>
    </SafeAreaView>
  );
}

const styles = StyleSheet.create({
  safe: { flex: 1, backgroundColor: "#f8f8f6" },
  container: { padding: 16, paddingBottom: 40 },
  title: { fontSize: 28, fontWeight: "700", color: "#1a1a1a", marginBottom: 4 },
  subtitle: { fontSize: 14, color: "#888", marginBottom: 24 },
  card: {
    backgroundColor: "#fff",
    borderRadius: 14,
    padding: 20,
    marginBottom: 12,
    shadowColor: "#000",
    shadowOffset: { width: 0, height: 1 },
    shadowOpacity: 0.06,
    shadowRadius: 4,
    elevation: 2,
  },
  category: { fontSize: 11, color: "#1a6fa8", fontWeight: "600", textTransform: "uppercase", letterSpacing: 0.5, marginBottom: 4 },
  name: { fontSize: 20, fontWeight: "700", color: "#1a1a1a", marginBottom: 4 },
  detail: { fontSize: 13, color: "#888" },
});