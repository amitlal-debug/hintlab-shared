contract NBAOnlineLaunchPromotion {
    address[] public participants;

     
    function selectRandomParticipant(uint256 totalParticipants, uint256 randomSeed)
        internal
        view
        returns (uint256 selectedIndex)
    {
        return addmod(uint256(block.blockhash(block.number - 1)), randomSeed, totalParticipants);
    }

     
    function awardPrizes() external {
        uint256 participantCount = participants.length;
        uint256 firstSeed = participantCount + block.timestamp;
        uint256 secondSeed = firstSeed + (participantCount * 2);

        address firstWinner = participants[selectRandomParticipant(participantCount, firstSeed)];
        address secondWinner = participants[selectRandomParticipant(participantCount, secondSeed)];

         
        while(secondWinner == firstWinner) {
            secondWinner = participants[selectRandomParticipant(participantCount, secondSeed)];
        }
        return;
    }
}