package com.fcsm301;

import java.io.BufferedReader;
import java.io.File;
import java.io.FileReader;
import java.io.IOException;
import java.util.ArrayList;
import java.util.List;

public class Main {
    public static List<String> readFile(String fileName) throws IOException {
        File file = new File(fileName);

        if (!file.exists()) {
            throw new IOException("File does not exist: " + fileName);
        }

        if (!file.canRead()) {
            throw new IOException("Cannot read file: " + fileName);
        }

        List<String> lines = new ArrayList<>();

        BufferedReader reader = new BufferedReader(new FileReader(file));
        String line;

        while ((line = reader.readLine()) != null) {
            lines.add(line);
        }

        reader.close();

        return lines;
    }

    public static void main(String[] args) {
        String filePath = "lab01/injava/src/main/resources";

        try {
            readFile(filePath).forEach(System.out::println);
        } catch (IOException e) {
            System.err.println("Error reading file: " + e.getMessage());
        }
    }
}
