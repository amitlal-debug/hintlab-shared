 
pragma solidity ^0.8.0;

contract ArtworkOwnership {
    struct Artwork {
        uint256 artworkId;
        string title;
        address creator;
    }

    mapping(uint256 => Artwork) public artworks;
    uint256 public totalArtworks;

    function mintArtwork(string memory title) external {
        totalArtworks++;
        artworks[totalArtworks] = Artwork(totalArtworks, title, msg.sender);
    }
}