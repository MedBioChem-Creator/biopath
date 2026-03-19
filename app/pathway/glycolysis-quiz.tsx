import glycolysis from "@/data/glycolysis";
import { Stack, useRouter } from "expo-router";
import React, { useRef, useState } from "react";
import {
    Animated,
    Dimensions,
    KeyboardAvoidingView,
    Platform,
    SafeAreaView,
    ScrollView,
    StyleSheet,
    Text,
    TextInput,
    TouchableOpacity,
    View,
} from "react-native";
import Svg, { Defs, Marker, Path, Polygon } from "react-native-svg";

import BpgStructural from "@/assets/projections/13bpg-structural.svg";
import Pg2Structural from "@/assets/projections/2pg-structural.svg";
import Pg3Structural from "@/assets/projections/3pg-structural.svg";
import DhapStructural from "@/assets/projections/dhap-structural.svg";
import F16bpFischer from "@/assets/projections/fructose-16bp-fischer.svg";
import F6pFischer from "@/assets/projections/fructose-6-phosphate-fischer.svg";
import G3pStructural from "@/assets/projections/g3p-structural.svg";
import G6pFischer from "@/assets/projections/glucose-6-phosphate-fischer.svg";
import GlucoseFischer from "@/assets/projections/glucose-fischer.svg";
import PepStructural from "@/assets/projections/pep-structural.svg";
import PyruvateStructural from "@/assets/projections/pyruvate-structural.svg";

const { width: SW, height: SH } = Dimensions.get("window");
const GUTTER = 16;
const GAP = 12;
const ARC_H = 130;
const CARD_W = (SW - GUTTER * 2 - GAP) / 2;
// Aspect-ratio height keeps molecule filling the card correctly on mobile.
// Cap at 65% of screen height so desktop cards don't become enormous.
const CARD_H = Math.min(
  Math.round(CARD_W * (1200 / 1320)),
  Math.round(SH * 0.65)
);
const BRANCH_CARD_H = Math.round(CARD_H * 0.45);
const ROW_W = SW - GUTTER * 2;

// ─── DATA ─────────────────────────────────────────────────────────────────────

const MOLECULES: Record<string, {
  name: string;
  aliases: string[];
  Svg: React.FC<any>;
}> = {
  glucose: { name: "Glucose", aliases: ["d-glucose", "glc"], Svg: GlucoseFischer },
  "glucose-6-phosphate": { name: "Glucose-6-phosphate", aliases: ["g6p", "glucose 6 phosphate", "g-6-p"], Svg: G6pFischer },
  "fructose-6-phosphate": { name: "Fructose-6-phosphate", aliases: ["f6p", "fructose 6 phosphate", "f-6-p"], Svg: F6pFischer },
  "fructose-1,6-bisphosphate": { name: "Fructose-1,6-bisphosphate", aliases: ["f16bp", "f1,6bp", "fructose 1,6 bisphosphate", "f-1,6-bp"], Svg: F16bpFischer },
  dhap: { name: "DHAP", aliases: ["dihydroxyacetone phosphate", "dihydroxyacetone-phosphate"], Svg: DhapStructural },
  "glyceraldehyde-3-phosphate": { name: "Glyceraldehyde-3-phosphate", aliases: ["g3p", "gap", "glyceraldehyde 3 phosphate"], Svg: G3pStructural },
  "1,3-bisphosphoglycerate": { name: "1,3-Bisphosphoglycerate", aliases: ["1,3-bpg", "1,3bpg", "13bpg", "bisphosphoglycerate"], Svg: BpgStructural },
  "3-phosphoglycerate": { name: "3-Phosphoglycerate", aliases: ["3pg", "3-pg", "3 phosphoglycerate"], Svg: Pg3Structural },
  "2-phosphoglycerate": { name: "2-Phosphoglycerate", aliases: ["2pg", "2-pg", "2 phosphoglycerate"], Svg: Pg2Structural },
  phosphoenolpyruvate: { name: "Phosphoenolpyruvate", aliases: ["pep", "phosphoenol pyruvate"], Svg: PepStructural },
  pyruvate: { name: "Pyruvate", aliases: ["pyruvic acid"], Svg: PyruvateStructural },
};

const SLIDES: {
  substrateId: string;
  productIds: string[];
  enzymeKey: number;
  isBranch?: boolean;
}[] = [
  { substrateId: "glucose",                   productIds: ["glucose-6-phosphate"],                enzymeKey: 1 },
  { substrateId: "glucose-6-phosphate",        productIds: ["fructose-6-phosphate"],               enzymeKey: 2 },
  { substrateId: "fructose-6-phosphate",       productIds: ["fructose-1,6-bisphosphate"],          enzymeKey: 3 },
  { substrateId: "fructose-1,6-bisphosphate",  productIds: ["dhap", "glyceraldehyde-3-phosphate"], enzymeKey: 4, isBranch: true },
  { substrateId: "glyceraldehyde-3-phosphate", productIds: ["1,3-bisphosphoglycerate"],            enzymeKey: 6 },
  { substrateId: "1,3-bisphosphoglycerate",    productIds: ["3-phosphoglycerate"],                 enzymeKey: 7 },
  { substrateId: "3-phosphoglycerate",         productIds: ["2-phosphoglycerate"],                 enzymeKey: 8 },
  { substrateId: "2-phosphoglycerate",         productIds: ["phosphoenolpyruvate"],                enzymeKey: 9 },
  { substrateId: "phosphoenolpyruvate",        productIds: ["pyruvate"],                           enzymeKey: 10 },
];

// ─── HELPERS ──────────────────────────────────────────────────────────────────

function norm(s: string) {
  return s.toLowerCase().replace(/[\s\-]/g, "").replace(/,/g, "");
}

function checkAnswer(input: string, molId: string) {
  const mol = MOLECULES[molId];
  const n = norm(input);
  if (!n || n.length < 2) return false;
  return [mol.name, ...mol.aliases].map(norm).some((t) => t === n);
}

// ─── ARC ARROW ────────────────────────────────────────────────────────────────
// Absolutely positioned AFTER cardsRow in JSX so it paints on top (zIndex: 10).
// Arc starts at top-center of left card (startX, ARC_H),
// curves up to near the top of the SVG (ctrlX, 16),
// ends at top-center of right card (endX, ARC_H).

function ArcArrow({ step, isBranch }: { step: (typeof glycolysis.steps)[0]; isBranch?: boolean }) {
  const isIrreversible = !step.reversible;
  const w = ROW_W;
  const h = ARC_H;

  const startX = CARD_W / 2;
  const endX = CARD_W + GAP + CARD_W / 2;
  const ctrlX = w / 2;
  const ctrlY = 16;  // arc peak — enough clearance for enzyme label

  // Both endpoints sit at y = h (bottom of arc SVG = top edge of cards)
  const arcPath = `M ${startX} ${h} Q ${ctrlX} ${ctrlY} ${endX} ${h}`;

  return (
    <View style={styles.arcWrapper} pointerEvents="none">
      <Svg width={w} height={h} style={StyleSheet.absoluteFill}>
        <Defs>
          <Marker
            id="arr"
            markerWidth="6"
            markerHeight="6"
            refX="6"
            refY="3"
            orient="auto"
          >
            <Polygon points="0,0 6,3 0,6" fill="#555" />
          </Marker>
        </Defs>
        <Path
          d={arcPath}
          stroke="#555"
          strokeWidth="2"
          fill="none"
          markerEnd="url(#arr)"
        />
      </Svg>
      {/* Enzyme label floats at the arc peak, centred horizontally */}
      <View style={styles.enzymeOverlay}>
        <View style={[styles.enzymeBox, isIrreversible && styles.enzymeBoxIrreversible]}>
          <Text style={styles.enzymeBoxText}>{step.enzyme}</Text>
          {isIrreversible && <Text style={styles.irreversibleTag}>IRREVERSIBLE</Text>}
          {isBranch && <Text style={styles.branchNote}>+ TPI (step 5)</Text>}
        </View>
      </View>
    </View>
  );
}

// ─── MOL CARD ─────────────────────────────────────────────────────────────────

function MolCard({
  molId,
  cardH,
  isSubstrate,
  inputValue,
  onChangeText,
  isCorrect,
  label,
}: {
  molId: string;
  cardH: number;
  isSubstrate: boolean;
  inputValue?: string;
  onChangeText?: (t: string) => void;
  isCorrect?: boolean;
  label?: string;
}) {
  const mol = MOLECULES[molId];
  const SvgComp = mol.Svg;

  return (
    <View style={styles.cardWrapper}>
      {label && <Text style={styles.cardLabel}>{label}</Text>}
      <View style={[
        styles.card,
        { width: CARD_W, height: cardH },
        !isSubstrate && isCorrect && styles.cardCorrect,
      ]}>
        <SvgComp width={CARD_W} height={cardH} />
      </View>
      {isSubstrate ? (
        <Text style={styles.cardName}>{mol.name}</Text>
      ) : (
        <TextInput
          style={[styles.cardInput, isCorrect && styles.cardInputCorrect]}
          value={isCorrect ? mol.name : inputValue}
          onChangeText={onChangeText}
          placeholder="Type name..."
          placeholderTextColor="#bbb"
          autoCapitalize="none"
          autoCorrect={false}
          editable={!isCorrect}
        />
      )}
    </View>
  );
}

// ─── QUIZ SLIDE ───────────────────────────────────────────────────────────────

function QuizSlide({ slideIndex, totalSlides, onComplete }: {
  slideIndex: number;
  totalSlides: number;
  onComplete: () => void;
}) {
  const slide = SLIDES[slideIndex];
  const step = glycolysis.steps.find((s) => s.stepNumber === slide.enzymeKey)!;

  const [inputs, setInputs] = useState<Record<string, string>>(
    Object.fromEntries(slide.productIds.map((id) => [id, ""]))
  );
  const [correct, setCorrect] = useState<Record<string, boolean>>(
    Object.fromEntries(slide.productIds.map((id) => [id, false]))
  );
  const [allCorrect, setAllCorrect] = useState(false);

  const cardH = slide.isBranch ? BRANCH_CARD_H : CARD_H;

  function handleInput(molId: string, text: string) {
    if (correct[molId]) return;
    setInputs((prev) => ({ ...prev, [molId]: text }));
    if (checkAnswer(text, molId)) {
      const newCorrect = { ...correct, [molId]: true };
      setCorrect(newCorrect);
      if (Object.values(newCorrect).every(Boolean)) setAllCorrect(true);
    }
  }

  const productCol = slide.isBranch ? (
    <View style={styles.branchCol}>
      {slide.productIds.map((id, i) => (
        <MolCard
          key={id}
          molId={id}
          cardH={cardH}
          isSubstrate={false}
          inputValue={inputs[id]}
          onChangeText={(t) => handleInput(id, t)}
          isCorrect={correct[id]}
          label={i === 0 ? "Product A" : "Product B"}
        />
      ))}
    </View>
  ) : (
    <MolCard
      molId={slide.productIds[0]}
      cardH={cardH}
      isSubstrate={false}
      inputValue={inputs[slide.productIds[0]]}
      onChangeText={(t) => handleInput(slide.productIds[0], t)}
      isCorrect={correct[slide.productIds[0]]}
    />
  );

  return (
    <ScrollView
      style={{ flex: 1, width: "100%" }}
      contentContainerStyle={styles.slideScrollContent}
      keyboardShouldPersistTaps="always"
    >
      <View style={styles.progressRow}>
        {SLIDES.map((_, i) => (
          <View key={i} style={[
            styles.progressDot,
            i === slideIndex && styles.progressDotActive,
            i < slideIndex && styles.progressDotDone,
          ]} />
        ))}
      </View>
      <Text style={styles.stepLabel}>Step {slide.enzymeKey}</Text>

      {/*
        reactionArea is a container of height (cardH + ARC_H).
        cardsRow sits at the bottom (justifyContent: flex-end).
        ArcArrow is absolutely positioned at top: 0 with height: ARC_H.
        CRITICAL: ArcArrow comes AFTER cardsRow in JSX so it paints on top.
      */}
      <View style={[styles.reactionArea, { height: cardH + ARC_H }]}>
        <View style={styles.cardsRow}>
          <MolCard molId={slide.substrateId} cardH={cardH} isSubstrate />
          <View style={{ width: GAP }} />
          {productCol}
        </View>
        <ArcArrow step={step} isBranch={slide.isBranch} />
      </View>

      {allCorrect && slideIndex < totalSlides - 1 && (
        <TouchableOpacity style={styles.continueBtn} onPress={onComplete}>
          <Text style={styles.continueBtnText}>Continue →</Text>
        </TouchableOpacity>
      )}
      {allCorrect && slideIndex === totalSlides - 1 && (
        <View style={styles.continueBtn}>
          <Text style={[styles.continueBtnText, { color: "#48bb78" }]}>
            🎉 Glycolysis complete!
          </Text>
        </View>
      )}
    </ScrollView>
  );
}

// ─── MAIN SCREEN ──────────────────────────────────────────────────────────────

export default function GlycolysisQuizScreen() {
  const router = useRouter();
  const [slideIndex, setSlideIndex] = useState(0);
  const slideAnim = useRef(new Animated.Value(0)).current;

  function advanceSlide() {
    if (slideIndex >= SLIDES.length - 1) return;
    Animated.timing(slideAnim, { toValue: -SW, duration: 280, useNativeDriver: true }).start(() => {
      setSlideIndex((i) => i + 1);
      slideAnim.setValue(SW);
      Animated.timing(slideAnim, { toValue: 0, duration: 280, useNativeDriver: true }).start();
    });
  }

  return (
    <SafeAreaView style={styles.safe}>
      <Stack.Screen options={{ headerShown: false }} />
      <KeyboardAvoidingView style={styles.flex} behavior={Platform.OS === "ios" ? "padding" : "height"}>
        <View style={styles.header}>
          <TouchableOpacity onPress={() => router.back()}>
            <Text style={styles.backBtn}>← Back</Text>
          </TouchableOpacity>
          <Text style={styles.headerTitle}>Glycolysis Quiz</Text>
          <Text style={styles.headerStep}>{slideIndex + 1}/{SLIDES.length}</Text>
        </View>
        <Animated.View style={[styles.flex, { transform: [{ translateX: slideAnim }] }]}>
          <QuizSlide
            key={slideIndex}
            slideIndex={slideIndex}
            totalSlides={SLIDES.length}
            onComplete={advanceSlide}
          />
        </Animated.View>
      </KeyboardAvoidingView>
    </SafeAreaView>
  );
}

// ─── STYLES ───────────────────────────────────────────────────────────────────

const styles = StyleSheet.create({
  safe: { flex: 1, backgroundColor: "#f8f8f6" },
  flex: { flex: 1 },
  header: {
    flexDirection: "row",
    alignItems: "center",
    justifyContent: "space-between",
    paddingHorizontal: 16,
    paddingVertical: 12,
    backgroundColor: "#fff",
    borderBottomWidth: 1,
    borderBottomColor: "#f0f0ee",
  },
  backBtn: { fontSize: 14, color: "#1a6fa8", fontWeight: "500" },
  headerTitle: { fontSize: 16, fontWeight: "700", color: "#1a1a1a" },
  headerStep: { fontSize: 14, color: "#888", fontWeight: "500" },
  slideScrollContent: {
    padding: GUTTER,
    alignItems: "center",
    paddingBottom: 40,
  },
  progressRow: { flexDirection: "row", gap: 6, marginBottom: 12 },
  progressDot: { width: 8, height: 8, borderRadius: 4, backgroundColor: "#d0d0ce" },
  progressDotActive: { backgroundColor: "#1a6fa8", width: 20 },
  progressDotDone: { backgroundColor: "#48bb78" },
  stepLabel: {
    fontSize: 12, fontWeight: "600", color: "#888",
    textTransform: "uppercase", letterSpacing: 0.5, marginBottom: 16,
  },
  reactionArea: {
    width: ROW_W,
    justifyContent: "flex-end",
  },
  cardsRow: {
    flexDirection: "row",
    alignItems: "flex-start",
    width: ROW_W,
  },
  // arcWrapper is absolutely positioned at the top of reactionArea.
  // zIndex: 10 ensures it paints above the cards.
  arcWrapper: {
    position: "absolute",
    top: 0,
    left: 0,
    right: 0,
    height: ARC_H,
    zIndex: 10,
  },
  enzymeOverlay: {
    position: "absolute",
    top: 0,
    left: 0,
    right: 0,
    bottom: 0,
    alignItems: "center",
    justifyContent: "center",
  },
  enzymeBox: {
    backgroundColor: "#f0f0ee",
    borderRadius: 8,
    paddingHorizontal: 10,
    paddingVertical: 5,
    alignItems: "center",
    maxWidth: ROW_W * 0.45,
  },
  enzymeBoxIrreversible: {
    backgroundColor: "#fff5f5",
    borderWidth: 1,
    borderColor: "#fed7d7",
  },
  enzymeBoxText: { fontSize: 10, fontWeight: "600", color: "#444", textAlign: "center" },
  irreversibleTag: {
    fontSize: 9, color: "#e53e3e", fontWeight: "600",
    textTransform: "uppercase", marginTop: 2,
  },
  branchNote: { fontSize: 9, color: "#888", marginTop: 2, textAlign: "center" },
  cardWrapper: { alignItems: "center" },
  card: {
    backgroundColor: "#fff",
    borderRadius: 14,
    borderWidth: 2,
    borderColor: "#e0e0de",
    overflow: "hidden",
    alignItems: "center",
    justifyContent: "center",
    shadowColor: "#000",
    shadowOffset: { width: 0, height: 1 },
    shadowOpacity: 0.06,
    shadowRadius: 4,
    elevation: 2,
  },
  cardCorrect: { borderColor: "#48bb78", backgroundColor: "#f0fff4" },
  cardName: { fontSize: 13, fontWeight: "600", color: "#1a1a1a", textAlign: "center", marginTop: 8 },
  cardLabel: {
    fontSize: 10, color: "#888", fontWeight: "600",
    textTransform: "uppercase", letterSpacing: 0.5, marginBottom: 4,
  },
  cardInput: {
    marginTop: 8,
    width: CARD_W,
    height: 38,
    borderRadius: 8,
    borderWidth: 1,
    borderColor: "#e0e0de",
    paddingHorizontal: 8,
    fontSize: 12,
    color: "#1a1a1a",
    backgroundColor: "#fafaf8",
    textAlign: "center",
  },
  cardInputCorrect: {
    borderColor: "#48bb78",
    backgroundColor: "#f0fff4",
    color: "#276749",
    fontWeight: "600",
  },
  branchCol: { gap: 8, alignItems: "center" },
  continueBtn: {
    marginTop: 20,
    paddingVertical: 12,
    paddingHorizontal: 32,
    backgroundColor: "#e8f4fd",
    borderRadius: 24,
  },
  continueBtnText: { fontSize: 15, fontWeight: "700", color: "#1a6fa8" },
});