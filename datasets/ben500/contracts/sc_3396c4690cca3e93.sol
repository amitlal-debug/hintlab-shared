contract Saturn {
    struct PendingLuck {
        uint64 blockNumber;
    }
    PendingLuck[] public pendingLuckArray;
    uint256 public currentPendingIndex;

    function handleLuckyPending(uint256 _skipAmount) private returns(bool) {
        if (currentPendingIndex < pendingLuckArray.length - _skipAmount) {
            uint256 _randomSeed = uint256(keccak256(abi.encodePacked((block.timestamp))));
            return _randomSeed > 0;
        }
    }
}