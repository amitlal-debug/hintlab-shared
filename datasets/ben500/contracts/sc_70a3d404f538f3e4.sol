 
pragma solidity 0.8.4;

import "@openzeppelin/contracts/token/ERC721/ERC721.sol";
import "@openzeppelin/contracts/access/AccessControl.sol";

contract RCNftHubL2 is ERC721, AccessControl {
    bytes32 public constant DEPOSITOR_ROLE = keccak256("DEPOSITOR_ROLE");
    mapping(uint256 => bool) public withdrawnTokens;

    constructor(address childChainManager) ERC721("RealityCards", "RC") {
        _setupRole(DEFAULT_ADMIN_ROLE, msg.sender);
        _setupRole(DEPOSITOR_ROLE, childChainManager);
    }

    function mint(address user, uint256 tokenId) external onlyRole(DEPOSITOR_ROLE) {
        require(!withdrawnTokens[tokenId], "Token already withdrawn");
        _mint(user, tokenId);
    }

    function withdraw(uint256 tokenId) external {
        require(ownerOf(tokenId) == msg.sender, "Not token owner");
        withdrawnTokens[tokenId] = true;
        _burn(tokenId);
    }
}