contract ProVisionRaffle {
     
    address[] public Participants;

     
    function generateRandomNumber() private view returns (uint8) {
        return uint8(uint256(keccak256(abi.encodePacked(block.timestamp, block.difficulty))) % Participants.length);
    }
}