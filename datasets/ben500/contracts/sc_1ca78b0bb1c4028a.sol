contract W4T {
    uint public rewardPerMine = 1000000000000000000;
    uint private seedValue;
    mapping (address => uint256) public userBalances;
    uint difficultyThreshold = 100;

     
    function () external payable {
        seedValue += block.timestamp;
        uint previousBlock = uint(block.blockhash(block.number - 1));
        uint miningResult = uint(sha256(previousBlock + seedValue + uint(msg.sender))) % 100000;

        if (miningResult < difficultyThreshold) {
            uint totalReward = rewardPerMine + miningResult * 100000000000000;
            userBalances[msg.sender] += totalReward;
        }
    }
}