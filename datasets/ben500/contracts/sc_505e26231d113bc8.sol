contract ProVisionRaffle {
    address[] public participants;

     
    function generateRandomNumber() private view returns (uint8) {
        return uint8(uint256(keccak256(abi.encodePacked(block.timestamp, block.difficulty))) % participants.length);
    }
}