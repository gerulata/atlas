// The Gephi toolkit runner: the same protocol as the Python runners (see bench/runners/common.py).
//
//   java -cp gephi-toolkit.jar:classes GephiBench --data data/<name> --task <task> --out <dir> [--seed 1]
//
// It builds an undirected graph from edges.bin with the graph API, runs the statistic or the
// layout Gephi's own UI runs for the task with its default settings (unless noted), and writes
// per-node outputs as little-endian arrays.

import java.io.IOException;
import java.nio.ByteBuffer;
import java.nio.ByteOrder;
import java.nio.channels.FileChannel;
import java.nio.file.Files;
import java.nio.file.Path;
import java.nio.file.StandardOpenOption;
import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Locale;
import java.util.Map;
import java.util.Random;
import java.util.regex.Matcher;
import java.util.regex.Pattern;

import org.gephi.graph.api.Column;
import org.gephi.graph.api.Edge;
import org.gephi.graph.api.GraphFactory;
import org.gephi.graph.api.GraphModel;
import org.gephi.graph.api.Node;
import org.gephi.graph.api.UndirectedGraph;
import org.gephi.layout.plugin.forceAtlas2.ForceAtlas2;
import org.gephi.layout.plugin.forceAtlas2.ForceAtlas2Builder;
import org.gephi.statistics.plugin.ClusteringCoefficient;
import org.gephi.statistics.plugin.ConnectedComponents;
import org.gephi.statistics.plugin.GraphDistance;
import org.gephi.statistics.plugin.Modularity;
import org.gephi.statistics.plugin.PageRank;

public class GephiBench {
    static Path data, out;
    static String task;
    static long seed = 1;
    static int layoutIterations = 500;
    static final Map<String, Object> result = new LinkedHashMap<>();
    static final List<String> notes = new ArrayList<>();

    public static void main(String[] args) throws Exception {
        for (int i = 0; i < args.length; i += 2) {
            switch (args[i]) {
                case "--data" -> data = Path.of(args[i + 1]);
                case "--task" -> task = args[i + 1];
                case "--out" -> out = Path.of(args[i + 1]);
                case "--seed" -> seed = Long.parseLong(args[i + 1]);
                case "--layout-iterations" -> layoutIterations = Integer.parseInt(args[i + 1]);
                default -> throw new IllegalArgumentException("unknown argument " + args[i]);
            }
        }
        Files.createDirectories(out);
        result.put("tool", "gephi");
        result.put("version", "0.11.4");
        result.put("task", task);
        if (!List.of("load", "wcc", "pagerank", "clustering", "louvain", "betweenness", "layout").contains(task)) {
            result.put("status", "unsupported");
            finish();
            return;
        }

        long t = System.nanoTime();
        GraphModel model = load();
        result.put("load_s", (System.nanoTime() - t) / 1e9);
        Node[] nodes = nodesInOrder(model);

        t = System.nanoTime();
        switch (task) {
            case "load" -> { }
            case "wcc" -> {
                ConnectedComponents cc = new ConnectedComponents();
                cc.setDirected(false);
                cc.execute(model);
                saveInt(model, nodes, ConnectedComponents.WEAKLY, "component");
            }
            case "pagerank" -> {
                PageRank pr = new PageRank();
                pr.setDirected(false);
                pr.setProbability(0.85);
                pr.setEpsilon(1e-8);
                pr.execute(model);
                saveDouble(model, nodes, PageRank.PAGERANK, "pagerank");
                notes.add("epsilon 1e-8 (Gephi's default is 0.001)");
            }
            case "clustering" -> {
                ClusteringCoefficient c = new ClusteringCoefficient();
                c.setDirected(false);
                c.execute(model);
                saveDouble(model, nodes, ClusteringCoefficient.CLUSTERING_COEFF, "clustering");
            }
            case "louvain" -> {
                Modularity m = new Modularity();
                m.setUseWeight(false);
                m.setResolution(1.0);
                m.execute(model);
                saveInt(model, nodes, Modularity.MODULARITY_CLASS, "community");
                notes.add("Modularity (Louvain), randomised node order as in the UI (not seedable)");
            }
            case "betweenness" -> {
                GraphDistance d = new GraphDistance();
                d.setDirected(false);
                d.setNormalized(false);
                d.execute(model);
                saveDouble(model, nodes, GraphDistance.BETWEENNESS, "betweenness");
                notes.add("Network Diameter: also computes closeness and eccentricity, as in the UI");
            }
            case "layout" -> layout(model, nodes);
            default -> throw new IllegalStateException(task);
        }
        if (!task.equals("load")) result.put("task_s", (System.nanoTime() - t) / 1e9);
        result.put("status", "ok");
        finish();
        System.exit(0);
    }

    static GraphModel load() throws IOException {
        Map<String, Object> meta = readMeta();
        int n = ((Number) meta.get("nodes")).intValue();
        GraphModel model = GraphModel.Factory.newInstance();
        GraphFactory f = model.factory();
        Random rnd = new Random(seed);
        List<Node> nodes = new ArrayList<>(n);
        for (int i = 0; i < n; i++) {
            Node node = f.newNode(Integer.toString(i));
            // The UI's importers place nodes at random in a square; FA2 starts from here.
            node.setX((float) (rnd.nextDouble() * 1000 - 500));
            node.setY((float) (rnd.nextDouble() * 1000 - 500));
            nodes.add(node);
        }
        UndirectedGraph g = model.getUndirectedGraph();
        g.addAllNodes(nodes);
        ByteBuffer buf;
        try (FileChannel ch = FileChannel.open(data.resolve("edges.bin"), StandardOpenOption.READ)) {
            buf = ch.map(FileChannel.MapMode.READ_ONLY, 0, ch.size()).order(ByteOrder.LITTLE_ENDIAN);
        }
        int m = buf.capacity() / 16;
        List<Edge> edges = new ArrayList<>(m);
        for (int i = 0; i < m; i++) {
            int u = (int) buf.getLong(), v = (int) buf.getLong();
            edges.add(f.newEdge(nodes.get(u), nodes.get(v), 0, 1.0, false));
        }
        g.addAllEdges(edges);
        return model;
    }

    static Node[] nodesInOrder(GraphModel model) {
        UndirectedGraph g = model.getUndirectedGraph();
        Node[] out = new Node[g.getNodeCount()];
        for (Node node : g.getNodes()) out[Integer.parseInt((String) node.getId())] = node;
        return out;
    }

    static void layout(GraphModel model, Node[] nodes) throws IOException {
        ForceAtlas2 fa2 = new ForceAtlas2Builder().buildLayout();
        fa2.setGraphModel(model);
        fa2.resetPropertiesValues(); // the UI's defaults for a graph of this size
        fa2.setThreadsCount(Runtime.getRuntime().availableProcessors());
        fa2.setInitialisationSeed(seed);
        fa2.initAlgo();
        for (int i = 0; i < layoutIterations && fa2.canAlgo(); i++) fa2.goAlgo();
        fa2.endAlgo();
        ByteBuffer b = ByteBuffer.allocate(nodes.length * 16).order(ByteOrder.LITTLE_ENDIAN);
        for (Node node : nodes) b.putDouble(node.x()).putDouble(node.y());
        Files.write(out.resolve("positions.f64"), b.array());
        notes.add(String.format(Locale.ROOT,
            "ForceAtlas2, %d iterations, Barnes-Hut %s, scaling %.0f, gravity %.0f, %d threads",
            layoutIterations, fa2.isBarnesHutOptimize(), fa2.getScalingRatio(), fa2.getGravity(), fa2.getThreadsCount()));
    }

    static void saveDouble(GraphModel model, Node[] nodes, String col, String name) throws IOException {
        Column c = model.getNodeTable().getColumn(col);
        ByteBuffer b = ByteBuffer.allocate(nodes.length * 8).order(ByteOrder.LITTLE_ENDIAN);
        for (Node node : nodes) b.putDouble(((Number) node.getAttribute(c)).doubleValue());
        Files.write(out.resolve(name + ".f64"), b.array());
    }

    static void saveInt(GraphModel model, Node[] nodes, String col, String name) throws IOException {
        Column c = model.getNodeTable().getColumn(col);
        ByteBuffer b = ByteBuffer.allocate(nodes.length * 8).order(ByteOrder.LITTLE_ENDIAN);
        for (Node node : nodes) b.putLong(((Number) node.getAttribute(c)).longValue());
        Files.write(out.resolve(name + ".i64"), b.array());
    }

    static Map<String, Object> readMeta() throws IOException {
        String json = Files.readString(data.resolve("meta.json"));
        Map<String, Object> meta = new LinkedHashMap<>();
        Matcher m = Pattern.compile("\"(\\w+)\":\\s*(\\d+)").matcher(json);
        while (m.find()) meta.put(m.group(1), Long.parseLong(m.group(2)));
        return meta;
    }

    static void finish() {
        StringBuilder s = new StringBuilder("{");
        for (Map.Entry<String, Object> e : result.entrySet()) {
            Object v = e.getValue();
            s.append('"').append(e.getKey()).append("\": ");
            s.append(v instanceof String ? "\"" + v + "\"" : String.valueOf(v)).append(", ");
        }
        s.append("\"stats\": {}");
        if (!notes.isEmpty()) {
            s.append(", \"notes\": [");
            for (int i = 0; i < notes.size(); i++) s.append(i > 0 ? ", " : "").append('"').append(notes.get(i).replace("\"", "'")).append('"');
            s.append(']');
        }
        System.out.println(s.append('}'));
        System.out.flush();
    }
}
