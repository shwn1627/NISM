import { MEDIA_MODEL_ID, MEDIA_NOTICE } from "../constants.js";

export default function ExperimentalMediaAssessment({
  media,
  legacy,
  legacyOverallMayIncludeMedia,
}) {
  const statusLabels = {
    indicators_observed: "Experimental manipulation indicators observed",
    potentially_manipulated: "Experimental manipulation indicators observed",
    no_indicators_detected: "No manipulation indicators detected by the experimental model",
    low_signal: "No manipulation indicators detected by the experimental model",
    inconclusive: "Inconclusive media assessment",
    unavailable: "Media analysis unavailable",
    not_run: "No media assessment was run",
    not_applicable: "Media assessment not applicable",
  };
  const assessment = media?.assessment || statusLabels[media?.status] || "No saved media assessment";
  const faceDetection = media?.face_detection;
  const score = media?.score;

  return (
    <section className="experimental-media" aria-labelledby="experimental-media-title">
      <div className="experimental-media-head">
        <h3 id="experimental-media-title">Experimental media analysis</h3>
        <span className="experimental-badge">Informational only</span>
      </div>
      <p className="experimental-notice">{MEDIA_NOTICE}</p>
      <p className="experimental-separation">
        This result is separate from and does not affect the overall investment fraud risk score.
      </p>
      <p><strong>Assessment:</strong> {assessment}</p>
      <p><strong>Model:</strong> {media?.model_id || (media ? MEDIA_MODEL_ID : "Not recorded")}</p>
      {score != null && (
        <p>
          <strong>Model output:</strong> mean fake-class softmax score {Number(score).toFixed(4)}
          {" "}(not a calibrated probability)
        </p>
      )}
      {media && (
        <p>
          <strong>Frames analysed:</strong> {media.frames_processed ?? "Not recorded"}
          {media.frames_sampled != null ? ` of ${media.frames_sampled} sampled` : ""}
        </p>
      )}
      {faceDetection && (
        <p>
          <strong>Face detection:</strong> {faceDetection.status};{" "}
          {faceDetection.faces_detected ?? 0} face(s) across{" "}
          {faceDetection.frames_with_faces ?? 0} frame(s) with detections, out of{" "}
          {faceDetection.frames_checked ?? 0} checked. Cropping{" "}
          {faceDetection.cropping_applied ? "was applied" : "was not applied"}.
        </p>
      )}
      {media?.processing_duration_ms != null && (
        <p><strong>Processing time:</strong> {media.processing_duration_ms} ms</p>
      )}
      {media?.indicators?.length > 0 && (
        <div>
          <strong>Observations</strong>
          <ul>{media.indicators.map((item, index) => <li key={index}>{item}</li>)}</ul>
        </div>
      )}
      {media?.limitations?.length > 0 && (
        <details>
          <summary>Limitations</summary>
          <ul>{media.limitations.map((item, index) => <li key={index}>{item}</li>)}</ul>
        </details>
      )}
      {legacy && (
        <p className="experimental-legacy">
          This older report did not save a separate experimental media assessment.
          {legacyOverallMayIncludeMedia
            ? " Its historical overall score may have included media; that score is shown unchanged and was not recalculated."
            : " Media was excluded from the saved overall risk calculation."}
        </p>
      )}
    </section>
  );
}
